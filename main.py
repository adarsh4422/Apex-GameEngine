"""
Apex Game Engine - Entry Point
Generates icon if needed, shows splash screen, then launches the editor.

Launch with: python main.py
"""
from __future__ import annotations

import sys
import os

# Handle PyInstaller bundled paths
if getattr(sys, 'frozen', False):
    # Running as compiled .exe
    APPLICATION_PATH = os.path.dirname(sys.executable)
    # PyInstaller extracts to _MEIPASS temp dir
    BUNDLE_PATH = getattr(sys, '_MEIPASS', APPLICATION_PATH)
else:
    # Running as script
    APPLICATION_PATH = os.path.dirname(os.path.abspath(__file__))
    BUNDLE_PATH = APPLICATION_PATH

# Ensure the project root is on the path
if APPLICATION_PATH not in sys.path:
    sys.path.insert(0, APPLICATION_PATH)
if BUNDLE_PATH not in sys.path:
    sys.path.insert(0, BUNDLE_PATH)

# Change working directory to the application path
os.chdir(APPLICATION_PATH)

# Ensure required directories exist
for dirname in ("assets", "scenes", "projects", "build"):
    os.makedirs(os.path.join(APPLICATION_PATH, dirname), exist_ok=True)


def main():
    # --- Step 1: Generate icon if needed ---
    try:
        from apex_icon import generate_icon_if_needed
        icon_path = os.path.join(APPLICATION_PATH, "apex.ico")
        generate_icon_if_needed(icon_path)
    except Exception as e:
        print(f"[Apex] Icon generation skipped: {e}")

    # --- Step 2: Initialize pygame (mixer only, no display) ---
    try:
        import pygame
        pygame.init()
    except Exception as e:
        print(f"[Apex] Pygame init warning: {e}")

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
        try:
            window = MainWindow()
            window.show()
        except Exception as e:
            print(f"[Apex] Error creating main window: {e}")
            import traceback
            traceback.print_exc()

    splash = SplashScreen()
    splash.finished.connect(on_splash_finished)
    splash.show()

    # --- Step 5: Run event loop ---
    sys.exit(app.exec())


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[Apex] Fatal error: {e}")
        import traceback
        traceback.print_exc()
        input("Press Enter to exit...")
