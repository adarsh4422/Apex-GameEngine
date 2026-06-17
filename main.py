"""
Apex Game Engine - Entry Point
Generates icon if needed, shows splash screen, then launches the editor.

Launch with: python main.py
"""
from __future__ import annotations

import sys
import os
import traceback

# Handle PyInstaller bundled paths
if getattr(sys, 'frozen', False):
    # Running as compiled .exe
    APPLICATION_PATH = os.path.dirname(sys.executable)
    BUNDLE_PATH = getattr(sys, '_MEIPASS', APPLICATION_PATH)
else:
    APPLICATION_PATH = os.path.dirname(os.path.abspath(__file__))
    BUNDLE_PATH = APPLICATION_PATH

# Ensure both paths are on sys.path
for p in [APPLICATION_PATH, BUNDLE_PATH]:
    if p not in sys.path:
        sys.path.insert(0, p)

os.chdir(APPLICATION_PATH)

# Crash log path
CRASH_LOG = os.path.join(APPLICATION_PATH, "apex_crash.log")


def write_crash_log(error_msg: str):
    """Write crash info to a log file for debugging."""
    try:
        with open(CRASH_LOG, "w", encoding="utf-8") as f:
            f.write("=== APEX GAME ENGINE CRASH LOG ===\n\n")
            f.write(f"APPLICATION_PATH: {APPLICATION_PATH}\n")
            f.write(f"BUNDLE_PATH: {BUNDLE_PATH}\n")
            f.write(f"sys.frozen: {getattr(sys, 'frozen', False)}\n")
            f.write(f"sys.executable: {sys.executable}\n")
            f.write(f"sys.path: {sys.path}\n")
            f.write(f"os.getcwd(): {os.getcwd()}\n\n")
            f.write(f"ERROR:\n{error_msg}\n")
    except Exception:
        pass


def main():
    # Ensure required directories exist
    for dirname in ("assets", "scenes", "projects", "build"):
        os.makedirs(os.path.join(APPLICATION_PATH, dirname), exist_ok=True)

    # --- Step 1: Generate icon if needed ---
    try:
        from apex_icon import generate_icon_if_needed
        icon_path = os.path.join(APPLICATION_PATH, "apex.ico")
        generate_icon_if_needed(icon_path)
    except Exception:
        pass  # Icon is optional

    # --- Step 2: Initialize pygame (mixer only, no display) ---
    try:
        import pygame
        pygame.init()
    except Exception:
        pass

    # --- Step 3: Create QApplication with theme ---
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QIcon, QFont
    from PyQt6.QtCore import Qt

    app = QApplication(sys.argv)
    app.setApplicationName("Apex Game Engine")
    app.setOrganizationName("Apex")
    app.setApplicationVersion("1.1.0")

    # Font
    font = QFont("Segoe UI", 9)
    app.setFont(font)

    # Icon
    icon_path = os.path.join(APPLICATION_PATH, "apex.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    # Apply theme
    try:
        from editor.app import APEX_QSS
        app.setStyleSheet(APEX_QSS)
    except Exception:
        pass  # Run unstyled if theme fails

    # --- Step 4: Show splash screen, then open editor ---
    from editor.splash import SplashScreen
    from editor.main_window import MainWindow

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
    try:
        main()
    except Exception as e:
        error_msg = traceback.format_exc()
        write_crash_log(error_msg)
        # Show error in a message box if possible
        try:
            from PyQt6.QtWidgets import QApplication, QMessageBox
            if not QApplication.instance():
                app = QApplication(sys.argv)
            QMessageBox.critical(
                None, "Apex - Startup Error",
                f"Apex Game Engine failed to start:\n\n{e}\n\nSee apex_crash.log for details."
            )
        except Exception:
            print(f"FATAL: {error_msg}")
            input("Press Enter to exit...")
