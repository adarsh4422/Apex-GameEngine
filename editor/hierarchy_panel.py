"""
Apex Game Engine - Hierarchy Panel
Scene hierarchy tree with drag-and-drop, context menu, and selection signals.
"""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QDockWidget, QTreeWidget, QTreeWidgetItem, QVBoxLayout,
    QWidget, QMenu, QInputDialog, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction

from engine.scene import Scene, GameObject, MeshRenderer, SpriteRenderer


class HierarchyPanel(QDockWidget):
    """
    Displays the scene graph as a tree. Supports selection, context menu,
    rename, delete, and basic drag-and-drop re-parenting.
    """

    object_selected = pyqtSignal(object)  # Emits GameObject or None
    scene_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__("Hierarchy", parent)
        self.setObjectName("HierarchyDock")
        self.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea
        )
        self.setMinimumWidth(220)

        self._scene: Scene | None = None
        self._uid_map: dict[str, GameObject] = {}

        # Main container
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Tree widget
        self._tree = QTreeWidget()
        self._tree.setHeaderLabels(["Scene"])
        self._tree.setColumnCount(1)
        self._tree.setAlternatingRowColors(True)
        self._tree.setRootIsDecorated(True)
        self._tree.setAnimated(True)
        self._tree.setIndentation(18)
        self._tree.setExpandsOnDoubleClick(True)
        self._tree.setSelectionMode(QTreeWidget.SelectionMode.SingleSelection)

        # Drag and drop
        self._tree.setDragEnabled(True)
        self._tree.setAcceptDrops(True)
        self._tree.setDropIndicatorShown(True)
        self._tree.setDragDropMode(QTreeWidget.DragDropMode.InternalMove)

        # Signals
        self._tree.itemSelectionChanged.connect(self._on_selection_changed)
        self._tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self._tree.customContextMenuRequested.connect(self._show_context_menu)

        layout.addWidget(self._tree)
        self.setWidget(container)

    # --- Public API ---

    def set_scene(self, scene: Scene):
        """Set the scene to display and rebuild the tree."""
        self._scene = scene
        self.refresh(scene)

    def refresh(self, scene: Scene | None = None):
        """Rebuild the entire tree from the scene graph."""
        if scene is not None:
            self._scene = scene

        self._tree.blockSignals(True)
        self._tree.clear()
        self._uid_map.clear()

        if self._scene is None:
            self._tree.blockSignals(False)
            return

        for go in self._scene.game_objects:
            self._add_tree_item(go, None)

        self._tree.expandAll()
        self._tree.blockSignals(False)

    def add_game_object(self, go: GameObject, parent_item: QTreeWidgetItem | None = None):
        """Add a single game object to the tree (and uid map)."""
        self._add_tree_item(go, parent_item)
        self._tree.expandAll()

    def remove_selected(self):
        """Remove the currently selected game object from the scene and tree."""
        items = self._tree.selectedItems()
        if not items:
            return

        item = items[0]
        uid = item.data(0, Qt.ItemDataRole.UserRole)
        go = self._uid_map.get(uid)

        if go is None:
            return

        # Remove from scene
        if self._scene:
            if go.parent:
                go.parent.children.remove(go)
                go.parent = None
            else:
                self._scene.remove_game_object(go)

        # Remove from tree
        parent = item.parent()
        if parent:
            parent.removeChild(item)
        else:
            index = self._tree.indexOfTopLevelItem(item)
            if index >= 0:
                self._tree.takeTopLevelItem(index)

        # Clean up uid map (recursive)
        self._remove_from_uid_map(go)

        self.scene_changed.emit()

    def get_selected_object(self) -> GameObject | None:
        """Return the currently selected GameObject, or None."""
        items = self._tree.selectedItems()
        if not items:
            return None
        uid = items[0].data(0, Qt.ItemDataRole.UserRole)
        return self._uid_map.get(uid)

    # --- Internal ---

    def _add_tree_item(self, go: GameObject, parent_item: QTreeWidgetItem | None):
        """Recursively add a GameObject and its children to the tree."""
        item = QTreeWidgetItem()
        item.setText(0, go.name)
        item.setData(0, Qt.ItemDataRole.UserRole, go.uid)
        item.setFlags(
            item.flags() |
            Qt.ItemFlag.ItemIsEditable |
            Qt.ItemFlag.ItemIsDragEnabled |
            Qt.ItemFlag.ItemIsDropEnabled
        )

        self._uid_map[go.uid] = go

        if parent_item:
            parent_item.addChild(item)
        else:
            self._tree.addTopLevelItem(item)

        # Recurse for children
        for child in go.children:
            self._add_tree_item(child, item)

    def _remove_from_uid_map(self, go: GameObject):
        """Recursively remove a GameObject and its children from the uid map."""
        self._uid_map.pop(go.uid, None)
        for child in go.children:
            self._remove_from_uid_map(child)

    def _on_selection_changed(self):
        """Handle tree selection change — emit object_selected signal."""
        items = self._tree.selectedItems()
        if items:
            uid = items[0].data(0, Qt.ItemDataRole.UserRole)
            go = self._uid_map.get(uid)
            self.object_selected.emit(go)
        else:
            self.object_selected.emit(None)

    def _show_context_menu(self, position):
        """Display the right-click context menu."""
        menu = QMenu(self)

        create_empty = QAction("Create Empty", self)
        create_empty.triggered.connect(lambda: self._request_create("Empty"))
        menu.addAction(create_empty)

        create_cube = QAction("Create Cube", self)
        create_cube.triggered.connect(lambda: self._request_create("Cube"))
        menu.addAction(create_cube)

        create_sphere = QAction("Create Sphere", self)
        create_sphere.triggered.connect(lambda: self._request_create("Sphere"))
        menu.addAction(create_sphere)

        create_sprite = QAction("Create Sprite", self)
        create_sprite.triggered.connect(lambda: self._request_create("Sprite"))
        menu.addAction(create_sprite)

        menu.addSeparator()

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self.remove_selected)
        items = self._tree.selectedItems()
        delete_action.setEnabled(len(items) > 0)
        menu.addAction(delete_action)

        menu.addSeparator()

        rename_action = QAction("Rename", self)
        rename_action.triggered.connect(self._rename_selected)
        rename_action.setEnabled(len(items) > 0)
        menu.addAction(rename_action)

        menu.exec(self._tree.viewport().mapToGlobal(position))

    def _request_create(self, object_type: str):
        """
        Request creation of a new game object.
        This is handled via the parent MainWindow which calls create_game_object.
        We emit scene_changed with the type info attached.
        """
        if self._scene is None:
            return

        if object_type == "Empty":
            go = GameObject(name="Empty")
            self._scene.add_game_object(go)
        elif object_type == "Cube":
            go = GameObject(name="Cube")
            mesh = MeshRenderer()
            mesh.mesh_type = "cube"
            mesh.color = [0.6, 0.6, 0.6, 1.0]
            go.add_component(mesh)
            self._scene.add_game_object(go)
        elif object_type == "Sphere":
            go = GameObject(name="Sphere")
            mesh = MeshRenderer()
            mesh.mesh_type = "sphere"
            mesh.color = [0.6, 0.6, 0.6, 1.0]
            go.add_component(mesh)
            self._scene.add_game_object(go)
        elif object_type == "Sprite":
            go = GameObject(name="Sprite")
            sprite = SpriteRenderer()
            sprite.sprite_path = ""
            sprite.color = [1.0, 1.0, 1.0, 1.0]
            sprite.width = 1.0
            sprite.height = 1.0
            go.add_component(sprite)
            self._scene.add_game_object(go)
        else:
            return

        self.refresh(self._scene)
        self.scene_changed.emit()

    def _rename_selected(self):
        """Rename the currently selected game object via input dialog."""
        items = self._tree.selectedItems()
        if not items:
            return

        item = items[0]
        uid = item.data(0, Qt.ItemDataRole.UserRole)
        go = self._uid_map.get(uid)

        if go is None:
            return

        new_name, ok = QInputDialog.getText(
            self, "Rename Object", "New name:", text=go.name
        )
        if ok and new_name.strip():
            go.name = new_name.strip()
            item.setText(0, go.name)
            self.scene_changed.emit()
