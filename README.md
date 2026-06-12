# Apex Game Engine 🎮

<p align="center">
  <strong>A professional, standalone game engine built with Python</strong><br>
  <em>PyQt6 • ModernGL • Pygame • PyInstaller</em>
</p>

---

## ✨ Features

- **Unity-Style Editor** — 6 dockable panels: Hierarchy, Viewport, Inspector, Project Browser, Console
- **3D Rendering** — ModernGL-powered viewport with grid, orbit camera (Alt+drag), zoom (scroll), FPS counter
- **2D Rendering** — Pygame-based 2D view toggle
- **Scene Graph** — Full GameObject/Component architecture with Transform, MeshRenderer, SpriteRenderer
- **Audio System** — AudioManager + AudioSource component (sound effects & background music via pygame.mixer)
- **Play Mode** — Serialize scene → run game loop → restore on stop
- **Build & Export** — Package your game as a standalone `.exe` via PyInstaller (no Python needed)
- **Premium Dark Theme** — Custom QSS with accent gradients, thin scrollbars, glow effects
- **Animated Splash Screen** — Geometric "A" logo with gradient fill & loading bar

## 🖥️ Editor Layout

```
┌──────────────────────────────────────────────────────────────┐
│  File | Edit | Assets | GameObject | Build | Help            │
├───────────┬─────────────────────────────────┬────────────────┤
│ HIERARCHY │     VIEWPORT  [▶ Play  ■ Stop]  │  INSPECTOR     │
│           │  (3D grid + camera, or 2D view) │  (Transform    │
│ QTree of  │  ModernGL/Pygame render surface  │   XYZ fields + │
│ GameObs   │  with FPS overlay               │   components)  │
├───────────┴─────────────────────────────────┴────────────────┤
│  PROJECT / ASSETS  (folder tree)  │  CONSOLE (color logs)    │
└──────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Option 1: Download the .exe
Download `Apex.exe` from the [Releases](https://github.com/adarsh4422/Apex-GameEngine/releases) page — no Python required.

### Option 2: Run from source
```bash
git clone https://github.com/adarsh4422/Apex-GameEngine.git
cd Apex-GameEngine
pip install -r requirements.txt
python main.py
```

## 📦 Requirements (for source)

- Python 3.9+
- PyQt6 >= 6.6.0
- pygame >= 2.5.0
- moderngl >= 5.10.0
- Pillow >= 10.0.0
- numpy >= 1.26.0
- PyInstaller >= 6.0.0

## 🏗️ Building the .exe yourself

```bash
python -m PyInstaller main.py --onefile --windowed --name=Apex --icon=apex.ico
```

## 🎨 Theme Colors

| Element | Color |
|---------|-------|
| Background | `#1A1A2E` |
| Panels | `#16213E` |
| Accent (Blue) | `#00BFFF` |
| Accent (Violet) | `#7B2FBE` |
| Text | `#E0E0E0` |
| Input BG | `#0D1117` |

## 📁 Project Structure

```
Apex-GameEngine/
├── main.py                 # Entry point
├── apex_icon.py            # Auto-generates apex.ico
├── requirements.txt
├── engine/
│   ├── scene.py            # Scene graph (Transform, GameObject, Components)
│   ├── camera.py           # Orbit camera
│   ├── primitives.py       # Mesh data + GLSL shaders
│   ├── renderer_3d.py      # ModernGL 3D renderer
│   ├── renderer_2d.py      # Pygame 2D renderer
│   ├── game_loop.py        # Play mode controller
│   └── audio.py            # AudioManager + AudioSource
├── editor/
│   ├── app.py              # QApplication + QSS theme
│   ├── splash.py           # Animated splash screen
│   ├── main_window.py      # Main window + dock layout
│   ├── hierarchy_panel.py  # Scene tree
│   ├── viewport_panel.py   # 3D/2D render viewport
│   ├── inspector_panel.py  # Object inspector
│   ├── project_panel.py    # File browser
│   ├── console_panel.py    # Color-coded logs
│   └── build_dialog.py     # PyInstaller export dialog
├── assets/                 # Game assets
├── scenes/                 # Scene files (.json)
└── projects/               # Project files
```

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>Create • Build • Deploy</strong><br>
  <em>© 2026 Apex Game Engine</em>
</p>
