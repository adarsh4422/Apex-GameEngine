"""
Apex Game Engine - Inspector Panel
Object property inspector with transform editing, component editors, and add/remove component support.
"""
from __future__ import annotations

from PyQt6.QtWidgets import (
    QDockWidget, QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QDoubleSpinBox, QGroupBox, QPushButton,
    QComboBox, QCheckBox, QSlider, QFileDialog, QMenu, QColorDialog,
    QSizePolicy, QSpacerItem
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont

from engine.scene import (
    GameObject, Component, MeshRenderer, SpriteRenderer,
    COMPONENT_REGISTRY
)
from engine.audio import AudioSource
from engine.scripting import ScriptComponent


class InspectorPanel(QDockWidget):
    """
    Displays and edits properties of the selected GameObject:
    name, transform, components, and add/remove component controls.
    """

    property_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__("Inspector", parent)
        self.setObjectName("InspectorDock")
        self.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea |
            Qt.DockWidgetArea.RightDockWidgetArea
        )
        self.setMinimumWidth(280)

        self._current_go: GameObject | None = None

        # Scroll area
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._content = QWidget()
        self._layout = QVBoxLayout(self._content)
        self._layout.setContentsMargins(8, 8, 8, 8)
        self._layout.setSpacing(8)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self._scroll.setWidget(self._content)
        self.setWidget(self._scroll)

        # Show empty state
        self._show_empty()

    # --- Public API ---

    def set_game_object(self, go: GameObject | None):
        """Set the game object to inspect. Pass None to clear."""
        self._current_go = go
        self._rebuild_ui()

    # --- UI Building ---

    def _clear_layout(self):
        """Remove all widgets from the layout."""
        while self._layout.count():
            child = self._layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
                child.widget().deleteLater()

    def _show_empty(self):
        """Show the 'no object selected' state."""
        self._clear_layout()
        label = QLabel("No object selected")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: #666666; font-style: italic; padding: 40px;")
        self._layout.addWidget(label)

    def _rebuild_ui(self):
        """Rebuild the inspector UI for the current game object."""
        self._clear_layout()

        if self._current_go is None:
            self._show_empty()
            return

        go = self._current_go

        # --- Name Field ---
        name_layout = QHBoxLayout()
        name_label = QLabel("Name")
        name_label.setFixedWidth(50)
        name_label.setStyleSheet("font-weight: bold;")
        name_edit = QLineEdit(go.name)
        name_edit.textChanged.connect(lambda text: self._on_name_changed(text))
        name_layout.addWidget(name_label)
        name_layout.addWidget(name_edit)

        name_container = QWidget()
        name_container.setLayout(name_layout)
        self._layout.addWidget(name_container)

        # UID label (read-only)
        uid_label = QLabel(f"UID: {go.uid}")
        uid_label.setStyleSheet("color: #666666; font-size: 8pt;")
        self._layout.addWidget(uid_label)

        # --- Transform Section ---
        transform_group = QGroupBox("Transform")
        transform_group.setCheckable(True)
        transform_group.setChecked(True)
        transform_layout = QVBoxLayout(transform_group)
        transform_layout.setSpacing(4)

        # Position
        pos_row = self._create_vector_row(
            "Position", go.transform.position,
            lambda vals: self._on_transform_changed("position", vals)
        )
        transform_layout.addWidget(pos_row)

        # Rotation
        rot_row = self._create_vector_row(
            "Rotation", go.transform.rotation,
            lambda vals: self._on_transform_changed("rotation", vals),
            min_val=-360.0, max_val=360.0
        )
        transform_layout.addWidget(rot_row)

        # Scale
        scale_row = self._create_vector_row(
            "Scale", go.transform.scale,
            lambda vals: self._on_transform_changed("scale", vals),
            min_val=0.01, max_val=1000.0, default_val=1.0
        )
        transform_layout.addWidget(scale_row)

        self._layout.addWidget(transform_group)

        # --- Components ---
        for comp in go.components:
            comp_widget = self._create_component_editor(comp)
            if comp_widget:
                self._layout.addWidget(comp_widget)

        # --- Add Component Button ---
        add_btn = QPushButton("+ Add Component")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #16213E;
                color: #00BFFF;
                border: 1px dashed #00BFFF;
                border-radius: 4px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00BFFF, stop:1 #7B2FBE);
                color: #FFFFFF;
                border: 1px solid #00BFFF;
            }
        """)
        add_btn.clicked.connect(self._show_add_component_menu)
        self._layout.addWidget(add_btn)

        # Spacer at bottom
        self._layout.addItem(QSpacerItem(
            0, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
        ))

    # --- Transform Helpers ---

    def _create_vector_row(
        self, label: str, values: list[float], callback,
        min_val: float = -10000.0, max_val: float = 10000.0,
        default_val: float = 0.0
    ) -> QWidget:
        """
        Create a labeled row with X/Y/Z QDoubleSpinBox controls.
        X=red-tinted, Y=green-tinted, Z=blue-tinted labels.
        """
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        lbl = QLabel(label)
        lbl.setFixedWidth(55)
        lbl.setStyleSheet("font-weight: bold; font-size: 8pt;")
        layout.addWidget(lbl)

        axis_colors = [
            ("#E06060", "X"),  # Red-ish
            ("#60C060", "Y"),  # Green-ish
            ("#6080E0", "Z"),  # Blue-ish
        ]

        spinboxes = []

        for i, (color, axis) in enumerate(axis_colors):
            axis_lbl = QLabel(axis)
            axis_lbl.setFixedWidth(14)
            axis_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            axis_lbl.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 8pt;")
            layout.addWidget(axis_lbl)

            spin = QDoubleSpinBox()
            spin.setRange(min_val, max_val)
            spin.setDecimals(2)
            spin.setSingleStep(0.1)
            spin.setValue(values[i] if i < len(values) else default_val)
            spin.setMinimumWidth(60)
            spin.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            spinboxes.append(spin)
            layout.addWidget(spin)

        # Connect signals (after all spinboxes created to avoid partial reads)
        def on_value_changed():
            vals = [s.value() for s in spinboxes]
            callback(vals)

        for spin in spinboxes:
            spin.valueChanged.connect(on_value_changed)

        return row

    def _on_name_changed(self, text: str):
        """Update the game object name."""
        if self._current_go and text.strip():
            self._current_go.name = text.strip()
            self.property_changed.emit()

    def _on_transform_changed(self, prop: str, values: list[float]):
        """Update a transform property (position, rotation, or scale)."""
        if self._current_go:
            setattr(self._current_go.transform, prop, values)
            self.property_changed.emit()

    # --- Component Editors ---

    def _create_component_editor(self, comp: Component) -> QWidget | None:
        """Create the appropriate editor widget for a component."""
        if isinstance(comp, MeshRenderer):
            return self._create_mesh_renderer_editor(comp)
        elif isinstance(comp, SpriteRenderer):
            return self._create_sprite_renderer_editor(comp)
        elif isinstance(comp, AudioSource):
            return self._create_audio_source_editor(comp)
        elif isinstance(comp, ScriptComponent):
            return self._create_script_component_editor(comp)
        else:
            return self._create_generic_component_editor(comp)

    def _create_mesh_renderer_editor(self, comp: MeshRenderer) -> QGroupBox:
        """Create editor for MeshRenderer component."""
        group = QGroupBox("Mesh Renderer")
        group.setCheckable(True)
        group.setChecked(True)
        layout = QVBoxLayout(group)
        layout.setSpacing(6)

        # Mesh Type dropdown
        type_row = QHBoxLayout()
        type_label = QLabel("Mesh Type")
        type_label.setFixedWidth(70)
        type_combo = QComboBox()
        type_combo.addItems(["cube", "sphere"])
        if comp.mesh_type in ["cube", "sphere"]:
            type_combo.setCurrentText(comp.mesh_type)
        type_combo.currentTextChanged.connect(lambda text: self._set_comp_attr(comp, "mesh_type", text))
        type_row.addWidget(type_label)
        type_row.addWidget(type_combo)
        type_container = QWidget()
        type_container.setLayout(type_row)
        layout.addWidget(type_container)

        # Color picker
        color_row = QHBoxLayout()
        color_label = QLabel("Color")
        color_label.setFixedWidth(70)
        color_btn = QPushButton()
        color_btn.setFixedSize(80, 24)
        r, g, b, a = [int(c * 255) for c in (comp.color if comp.color else [255, 255, 255, 255])]
        color_btn.setStyleSheet(
            f"background-color: rgba({r},{g},{b},{a}); border: 1px solid #2A2A4A; border-radius: 3px;"
        )
        color_btn.setToolTip("Click to change color")
        color_btn.clicked.connect(lambda: self._pick_color(comp, color_btn))
        color_row.addWidget(color_label)
        color_row.addWidget(color_btn)
        color_row.addStretch()
        color_container = QWidget()
        color_container.setLayout(color_row)
        layout.addWidget(color_container)

        # Remove button
        remove_btn = self._create_remove_button(comp)
        layout.addWidget(remove_btn)

        return group

    def _create_sprite_renderer_editor(self, comp: SpriteRenderer) -> QGroupBox:
        """Create editor for SpriteRenderer component."""
        group = QGroupBox("Sprite Renderer")
        group.setCheckable(True)
        group.setChecked(True)
        layout = QVBoxLayout(group)
        layout.setSpacing(6)

        # Sprite Path
        path_row = QHBoxLayout()
        path_label = QLabel("Sprite")
        path_label.setFixedWidth(50)
        path_edit = QLineEdit(comp.sprite_path or "")
        path_edit.textChanged.connect(lambda text: self._set_comp_attr(comp, "sprite_path", text))
        browse_btn = QPushButton("...")
        browse_btn.setFixedWidth(30)
        browse_btn.clicked.connect(lambda: self._browse_file(path_edit, "Images (*.png *.jpg *.bmp)"))
        path_row.addWidget(path_label)
        path_row.addWidget(path_edit)
        path_row.addWidget(browse_btn)
        path_container = QWidget()
        path_container.setLayout(path_row)
        layout.addWidget(path_container)

        # Width / Height
        dim_row = QHBoxLayout()
        w_label = QLabel("W")
        w_label.setFixedWidth(15)
        w_spin = QDoubleSpinBox()
        w_spin.setRange(0.01, 10000)
        w_spin.setValue(comp.width if hasattr(comp, 'width') else 1.0)
        w_spin.valueChanged.connect(lambda v: self._set_comp_attr(comp, "width", v))

        h_label = QLabel("H")
        h_label.setFixedWidth(15)
        h_spin = QDoubleSpinBox()
        h_spin.setRange(0.01, 10000)
        h_spin.setValue(comp.height if hasattr(comp, 'height') else 1.0)
        h_spin.valueChanged.connect(lambda v: self._set_comp_attr(comp, "height", v))

        dim_row.addWidget(w_label)
        dim_row.addWidget(w_spin)
        dim_row.addWidget(h_label)
        dim_row.addWidget(h_spin)
        dim_container = QWidget()
        dim_container.setLayout(dim_row)
        layout.addWidget(dim_container)

        # Color picker
        color_row = QHBoxLayout()
        color_label = QLabel("Color")
        color_label.setFixedWidth(50)
        color_btn = QPushButton()
        color_btn.setFixedSize(80, 24)
        r, g, b, a = [int(c * 255) for c in (comp.color if comp.color else [255, 255, 255, 255])]
        color_btn.setStyleSheet(
            f"background-color: rgba({r},{g},{b},{a}); border: 1px solid #2A2A4A; border-radius: 3px;"
        )
        color_btn.clicked.connect(lambda: self._pick_color(comp, color_btn))
        color_row.addWidget(color_label)
        color_row.addWidget(color_btn)
        color_row.addStretch()
        color_container = QWidget()
        color_container.setLayout(color_row)
        layout.addWidget(color_container)

        # Remove button
        remove_btn = self._create_remove_button(comp)
        layout.addWidget(remove_btn)

        return group

    def _create_audio_source_editor(self, comp: AudioSource) -> QGroupBox:
        """Create editor for AudioSource component."""
        group = QGroupBox("Audio Source")
        group.setCheckable(True)
        group.setChecked(True)
        layout = QVBoxLayout(group)
        layout.setSpacing(6)

        # Audio Path
        path_row = QHBoxLayout()
        path_label = QLabel("Audio")
        path_label.setFixedWidth(50)
        path_edit = QLineEdit(comp.audio_path or "")
        path_edit.textChanged.connect(lambda text: self._set_comp_attr(comp, "audio_path", text))
        browse_btn = QPushButton("...")
        browse_btn.setFixedWidth(30)
        browse_btn.clicked.connect(
            lambda: self._browse_file(path_edit, "Audio (*.wav *.mp3 *.ogg)")
        )
        path_row.addWidget(path_label)
        path_row.addWidget(path_edit)
        path_row.addWidget(browse_btn)
        path_container = QWidget()
        path_container.setLayout(path_row)
        layout.addWidget(path_container)

        # Volume slider
        vol_row = QHBoxLayout()
        vol_label = QLabel("Volume")
        vol_label.setFixedWidth(50)
        vol_slider = QSlider(Qt.Orientation.Horizontal)
        vol_slider.setRange(0, 100)
        vol_slider.setValue(int((comp.volume if hasattr(comp, 'volume') else 1.0) * 100))
        vol_value_label = QLabel(f"{vol_slider.value()}%")
        vol_value_label.setFixedWidth(35)

        def on_vol_changed(val):
            comp.volume = val / 100.0
            vol_value_label.setText(f"{val}%")
            self.property_changed.emit()

        vol_slider.valueChanged.connect(on_vol_changed)
        vol_row.addWidget(vol_label)
        vol_row.addWidget(vol_slider)
        vol_row.addWidget(vol_value_label)
        vol_container = QWidget()
        vol_container.setLayout(vol_row)
        layout.addWidget(vol_container)

        # Checkboxes
        loop_check = QCheckBox("Loop")
        loop_check.setChecked(comp.loop if hasattr(comp, 'loop') else False)
        loop_check.toggled.connect(lambda v: self._set_comp_attr(comp, "loop", v))
        layout.addWidget(loop_check)

        play_on_start_check = QCheckBox("Play on Start")
        play_on_start_check.setChecked(comp.play_on_start if hasattr(comp, 'play_on_start') else False)
        play_on_start_check.toggled.connect(lambda v: self._set_comp_attr(comp, "play_on_start", v))
        layout.addWidget(play_on_start_check)

        is_music_check = QCheckBox("Is Music")
        is_music_check.setChecked(comp.is_music if hasattr(comp, 'is_music') else False)
        is_music_check.toggled.connect(lambda v: self._set_comp_attr(comp, "is_music", v))
        layout.addWidget(is_music_check)

        # Play / Stop test buttons
        test_row = QHBoxLayout()
        play_test_btn = QPushButton("▶ Play")
        play_test_btn.setFixedWidth(70)
        play_test_btn.setStyleSheet("""
            QPushButton {
                background-color: #1B4332; color: #52B788;
                border: 1px solid #2D6A4F; border-radius: 3px;
            }
            QPushButton:hover { background-color: #2D6A4F; color: #95D5B2; }
        """)
        play_test_btn.clicked.connect(lambda: self._test_play_audio(comp))

        stop_test_btn = QPushButton("■ Stop")
        stop_test_btn.setFixedWidth(70)
        stop_test_btn.setStyleSheet("""
            QPushButton {
                background-color: #4A1520; color: #FF6B6B;
                border: 1px solid #6B2030; border-radius: 3px;
            }
            QPushButton:hover { background-color: #6B2030; color: #FF8B8B; }
        """)
        stop_test_btn.clicked.connect(lambda: self._test_stop_audio(comp))

        test_row.addWidget(play_test_btn)
        test_row.addWidget(stop_test_btn)
        test_row.addStretch()
        test_container = QWidget()
        test_container.setLayout(test_row)
        layout.addWidget(test_container)

        # Remove button
        remove_btn = self._create_remove_button(comp)
        layout.addWidget(remove_btn)

        return group

    def _create_generic_component_editor(self, comp: Component) -> QGroupBox:
        """Create a minimal editor for unknown component types."""
        type_name = type(comp).__name__
        group = QGroupBox(type_name)
        group.setCheckable(True)
        group.setChecked(True)
        layout = QVBoxLayout(group)

        info_label = QLabel(f"Component: {type_name}")
        info_label.setStyleSheet("color: #999999; font-style: italic;")
        layout.addWidget(info_label)

        remove_btn = self._create_remove_button(comp)
        layout.addWidget(remove_btn)

        return group

    # --- Helpers ---

    def _create_remove_button(self, comp: Component) -> QPushButton:
        """Create a small remove component button."""
        btn = QPushButton("✕ Remove Component")
        btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #FF6B6B;
                border: 1px solid #4A1520;
                border-radius: 3px;
                padding: 3px 8px;
                font-size: 8pt;
            }
            QPushButton:hover {
                background-color: #4A1520;
                color: #FF8B8B;
            }
        """)
        btn.clicked.connect(lambda: self._remove_component(comp))
        return btn

    def _set_comp_attr(self, comp: Component, attr: str, value):
        """Set a component attribute and emit property_changed."""
        setattr(comp, attr, value)
        self.property_changed.emit()

    def _pick_color(self, comp, btn: QPushButton):
        """Open a color dialog and update the component color."""
        current = comp.color if comp.color else [1.0, 1.0, 1.0, 1.0]
        initial = QColor(
            int(current[0] * 255),
            int(current[1] * 255),
            int(current[2] * 255),
            int(current[3] * 255) if len(current) > 3 else 255
        )
        color = QColorDialog.getColor(
            initial, self, "Select Color",
            QColorDialog.ColorDialogOption.ShowAlphaChannel
        )
        if color.isValid():
            comp.color = [
                color.redF(), color.greenF(), color.blueF(), color.alphaF()
            ]
            btn.setStyleSheet(
                f"background-color: rgba({color.red()},{color.green()},{color.blue()},{color.alpha()});"
                f"border: 1px solid #2A2A4A; border-radius: 3px;"
            )
            self.property_changed.emit()

    def _browse_file(self, line_edit: QLineEdit, filter_str: str):
        """Open a file dialog and set the result in the line edit."""
        path, _ = QFileDialog.getOpenFileName(self, "Select File", "", filter_str)
        if path:
            line_edit.setText(path)

    def _test_play_audio(self, comp: AudioSource):
        """Test play an audio source."""
        try:
            comp.play()
        except Exception as e:
            pass

    def _test_stop_audio(self, comp: AudioSource):
        """Test stop an audio source."""
        try:
            comp.stop()
        except Exception as e:
            pass

    def _remove_component(self, comp: Component):
        """Remove a component from the current game object and rebuild UI."""
        if self._current_go and comp in self._current_go.components:
            self._current_go.components.remove(comp)
            self._rebuild_ui()
            self.property_changed.emit()

    def _show_add_component_menu(self):
        """Show a dropdown menu to add a new component."""
        menu = QMenu(self)

        mesh_action = menu.addAction("Mesh Renderer")
        mesh_action.triggered.connect(lambda: self._add_component(MeshRenderer))

        sprite_action = menu.addAction("Sprite Renderer")
        sprite_action.triggered.connect(lambda: self._add_component(SpriteRenderer))

        audio_action = menu.addAction("Audio Source")
        audio_action.triggered.connect(lambda: self._add_component(AudioSource))

        menu.addSeparator()
        script_action = menu.addAction("Script (Python)")
        script_action.triggered.connect(lambda: self._add_component(ScriptComponent))

        # Position menu below the button
        sender = self.sender()
        if sender:
            pos = sender.mapToGlobal(sender.rect().bottomLeft())
            menu.exec(pos)
        else:
            menu.exec()

    def _add_component(self, comp_class):
        """Add a new component to the current game object."""
        if self._current_go is None:
            return

        comp = comp_class()

        # Set defaults
        if isinstance(comp, MeshRenderer):
            comp.mesh_type = "cube"
            comp.color = [0.6, 0.6, 0.6, 1.0]
        elif isinstance(comp, SpriteRenderer):
            comp.sprite_path = ""
            comp.color = [1.0, 1.0, 1.0, 1.0]
            comp.width = 1.0
            comp.height = 1.0
        elif isinstance(comp, AudioSource):
            comp.audio_path = ""
            comp.volume = 1.0
            comp.loop = False
            comp.play_on_start = False
            comp.is_music = False
        elif isinstance(comp, ScriptComponent):
            comp.script_path = ""
            comp.script_source = ""

        self._current_go.add_component(comp)
        self._rebuild_ui()
        self.property_changed.emit()

    # --- Script Component Editor ---

    def _create_script_component_editor(self, comp: ScriptComponent) -> QGroupBox:
        """Create editor for ScriptComponent."""
        group = QGroupBox("Script (Python)")
        group.setCheckable(True)
        group.setChecked(comp.enabled)
        group.toggled.connect(lambda checked: self._set_comp_enabled(comp, checked))
        layout = QVBoxLayout(group)

        # Script path
        path_layout = QHBoxLayout()
        path_label = QLabel("Script File:")
        path_label.setFixedWidth(70)
        path_layout.addWidget(path_label)

        path_edit = QLineEdit(comp.script_path)
        path_edit.setPlaceholderText("Path to .py script...")
        path_edit.textChanged.connect(lambda text: setattr(comp, 'script_path', text))
        path_edit.textChanged.connect(lambda: self.property_changed.emit())
        path_layout.addWidget(path_edit)

        browse_btn = QPushButton("...")
        browse_btn.setFixedWidth(30)
        browse_btn.clicked.connect(lambda: self._browse_script_path(comp, path_edit))
        path_layout.addWidget(browse_btn)
        layout.addLayout(path_layout)

        # Edit script button
        btn_layout = QHBoxLayout()

        edit_btn = QPushButton("Edit Script")
        edit_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00BFFF, stop:1 #7B2FBE);
                color: white; font-weight: bold;
                border: none; border-radius: 3px; padding: 5px 12px;
            }
        """)
        edit_btn.clicked.connect(lambda: self._open_script_editor(comp))
        btn_layout.addWidget(edit_btn)

        compile_btn = QPushButton("Compile")
        compile_btn.clicked.connect(lambda: self._compile_script(comp))
        btn_layout.addWidget(compile_btn)

        layout.addLayout(btn_layout)

        # Script source preview
        if comp.script_source and not comp.script_path:
            preview = QLabel("Inline script (" + str(len(comp.script_source.splitlines())) + " lines)")
            preview.setStyleSheet("color: #7B2FBE; font-style: italic;")
            layout.addWidget(preview)
        elif comp.script_path:
            info = QLabel(comp.script_path.split('/')[-1].split('\\')[-1] if comp.script_path else "No file")
            info.setStyleSheet("color: #00BFFF; font-style: italic;")
            layout.addWidget(info)

        # Remove button
        remove_btn = QPushButton("Remove")
        remove_btn.setFixedWidth(60)
        remove_btn.setStyleSheet("QPushButton { color: #FF4444; }")
        remove_btn.clicked.connect(lambda: self._remove_component(comp))
        layout.addWidget(remove_btn, alignment=Qt.AlignmentFlag.AlignRight)

        return group

    def _browse_script_path(self, comp: ScriptComponent, line_edit: QLineEdit):
        """Browse for a .py script file."""
        import os
        start_dir = os.path.join(os.getcwd(), "assets")
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Script", start_dir,
            "Python Scripts (*.py);;All Files (*)"
        )
        if path:
            comp.script_path = path
            line_edit.setText(path)
            self.property_changed.emit()

    def _open_script_editor(self, comp: ScriptComponent):
        """Open the script editor dialog."""
        import os
        from editor.script_editor import ScriptEditorDialog

        # Load source from file or inline
        source = comp.script_source
        if comp.script_path and os.path.isfile(comp.script_path):
            try:
                with open(comp.script_path, 'r', encoding='utf-8') as f:
                    source = f.read()
            except Exception:
                pass
        elif not source:
            # Provide a template
            source = '''# Apex Game Script\n# Available: game_object, transform, Time, Input, Debug, Vector3\n\ndef start():\n    Debug.log("Hello from " + game_object.name)\n\ndef update():\n    speed = 2.0\n    transform.rotation[1] += speed * Time.delta_time\n'''

        result = ScriptEditorDialog.edit_script(source, "Script Editor", self)
        if result is not None:
            if comp.script_path and os.path.isfile(comp.script_path):
                # Save back to file
                try:
                    with open(comp.script_path, 'w', encoding='utf-8') as f:
                        f.write(result)
                except Exception:
                    pass
            else:
                comp.script_source = result
            self._rebuild_ui()
            self.property_changed.emit()

    def _compile_script(self, comp: ScriptComponent):
        """Test-compile the script."""
        success = comp.compile_script()
        if success:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Compile", "Script compiled successfully!")
        else:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "Compile Error", "Script has errors. Check the console.")

    def _set_comp_enabled(self, comp: Component, enabled: bool):
        comp.enabled = enabled
        self.property_changed.emit()
