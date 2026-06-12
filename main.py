"""
Apex Game Engine — Entry Point
Generates icon if needed, shows splash screen, then launches the editor.

Launch with: python main.py
"""

import sys
import os

# Ensure the project root is on the path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Ensure required directories exist
for dirname in ("assets", "scenes", "projects", "build"):
    os.makedirs(os.path.join(PROJECT_ROOT, dirname), exist_ok=True)


def main():
    # --- Step 1: Generate icon if needed ---
    from apex_icon import generate_icon_if_needed
    icon_path = os.path.join(PROJECT_ROOT, "apex.ico")
    generate_icon_if_needed(icon_path)

    # --- Step 2: Initialize pygame (mixer only, no display) ---
    import pygame
    pygame.init()

    # --- Step 3: Create QApplication with theme ---
    from editor.app import create_application
    app = create_application(sys.argv)

    # --- Step 4: Show splash screen, then open editor ---
    from editor.splash import SplashScreen
    from editor.main_window import MainWindow

    # We need to keep references alive
    window = None

    def on_splash_finished():
        nonlocal window
        window = MainWindow()
        window.show()

    splash = SplashScreen()
    splash.finished.connect(on_splash_finished)
    splash.show()

    # --- Step 5: Run event loop ---
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
