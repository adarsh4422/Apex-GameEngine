"""
Apex Game Engine - Animated Splash Screen
Displays a branded splash with geometric logo, loading bar, and fade-out animation.
"""
from __future__ import annotations

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, pyqtSignal,
    QRectF, QPointF, QTimer
)
from PyQt6.QtGui import (
    QPainter, QPainterPath, QLinearGradient, QColor, QFont,
    QPen, QBrush, QRadialGradient
)


class SplashScreen(QWidget):
    """
    Animated splash screen with geometric 'A' logo, loading bar, and fade-out.
    Emits `finished` when the splash sequence is complete.
    """

    finished = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SplashScreen
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self.setFixedSize(600, 400)

        # Center on screen
        screen = self.screen()
        if screen:
            screen_geo = screen.availableGeometry()
            x = (screen_geo.width() - 600) // 2
            y = (screen_geo.height() - 400) // 2
            self.move(x, y)

        # Internal progress value
        self._progress = 0.0
        self._opacity = 1.0

        # Loading bar animation
        self._progress_anim = QPropertyAnimation(self, b"progress")
        self._progress_anim.setDuration(2000)
        self._progress_anim.setStartValue(0.0)
        self._progress_anim.setEndValue(1.0)
        self._progress_anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._progress_anim.finished.connect(self._on_progress_done)

        # Fade-out animation
        self._fade_anim = QPropertyAnimation(self, b"windowOpacity")
        self._fade_anim.setDuration(300)
        self._fade_anim.setStartValue(1.0)
        self._fade_anim.setEndValue(0.0)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self._fade_anim.finished.connect(self._on_fade_done)

    # --- Custom Properties ---

    def get_progress(self) -> float:
        return self._progress

    def set_progress(self, value: float):
        self._progress = value
        self.update()

    progress = pyqtProperty(float, fget=get_progress, fset=set_progress)

    # --- Animation Flow ---

    def start_animation(self):
        """Begin the splash loading animation sequence."""
        self._progress_anim.start()

    def _on_progress_done(self):
        """Called when the loading bar finishes — begin fade-out."""
        QTimer.singleShot(200, self._fade_anim.start)

    def _on_fade_done(self):
        """Called when the fade-out finishes — close and emit finished."""
        self.close()
        self.finished.emit()

    # --- Paint ---

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        w, h = self.width(), self.height()

        # Background
        painter.fillRect(0, 0, w, h, QColor("#0D0D0D"))

        # Subtle radial gradient overlay for depth
        radial = QRadialGradient(QPointF(w / 2, h / 2 - 40), 250)
        radial.setColorAt(0, QColor(0, 191, 255, 15))
        radial.setColorAt(0.5, QColor(123, 47, 190, 8))
        radial.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(radial))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRect(0, 0, w, h)

        self._draw_logo(painter, w, h)
        self._draw_text(painter, w, h)
        self._draw_loading_bar(painter, w, h)

        painter.end()

    def _draw_logo(self, painter: QPainter, w: int, h: int):
        """Draw a geometric 'A' logo with gradient fill and glow effect."""
        cx = w / 2
        logo_top = 60
        logo_bottom = 220
        logo_width = 130

        # Build the 'A' shape path
        # Outer triangle
        outer = QPainterPath()
        outer.moveTo(cx, logo_top)
        outer.lineTo(cx - logo_width / 2, logo_bottom)
        outer.lineTo(cx + logo_width / 2, logo_bottom)
        outer.closeSubpath()

        # Inner triangle (cutout)
        inner_top = logo_top + 80
        inner_width = 40
        inner = QPainterPath()
        inner.moveTo(cx, inner_top)
        inner.lineTo(cx - inner_width / 2, logo_bottom)
        inner.lineTo(cx + inner_width / 2, logo_bottom)
        inner.closeSubpath()

        # Crossbar
        crossbar_y = logo_top + 115
        crossbar_h = 12
        crossbar = QPainterPath()
        # Calculate crossbar width at that height using triangle geometry
        frac = (crossbar_y - logo_top) / (logo_bottom - logo_top)
        half_w_at_y = (logo_width / 2) * frac
        crossbar.addRect(QRectF(
            cx - half_w_at_y - 2, crossbar_y,
            half_w_at_y * 2 + 4, crossbar_h
        ))

        # Combined path: outer minus inner, plus crossbar
        a_path = outer.subtracted(inner)
        a_path = a_path.united(crossbar)

        # Glow effect — larger, semi-transparent version behind
        glow_scale = 1.08
        painter.save()
        painter.translate(cx, (logo_top + logo_bottom) / 2)
        painter.scale(glow_scale, glow_scale)
        painter.translate(-cx, -(logo_top + logo_bottom) / 2)

        glow_gradient = QLinearGradient(QPointF(cx, logo_top), QPointF(cx, logo_bottom))
        glow_gradient.setColorAt(0, QColor(0, 191, 255, 40))
        glow_gradient.setColorAt(1, QColor(123, 47, 190, 40))
        painter.setBrush(QBrush(glow_gradient))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(a_path)
        painter.restore()

        # Second glow layer
        painter.save()
        painter.translate(cx, (logo_top + logo_bottom) / 2)
        painter.scale(1.04, 1.04)
        painter.translate(-cx, -(logo_top + logo_bottom) / 2)

        glow2 = QLinearGradient(QPointF(cx, logo_top), QPointF(cx, logo_bottom))
        glow2.setColorAt(0, QColor(0, 191, 255, 60))
        glow2.setColorAt(1, QColor(123, 47, 190, 60))
        painter.setBrush(QBrush(glow2))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(a_path)
        painter.restore()

        # Main logo fill — gradient from cyan top to purple bottom
        gradient = QLinearGradient(QPointF(cx, logo_top), QPointF(cx, logo_bottom))
        gradient.setColorAt(0, QColor("#00BFFF"))
        gradient.setColorAt(1, QColor("#7B2FBE"))
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPath(a_path)

        # Subtle edge highlight
        highlight_pen = QPen(QColor(255, 255, 255, 30), 1.0)
        painter.setPen(highlight_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(outer)

    def _draw_text(self, painter: QPainter, w: int, h: int):
        """Draw engine name and version text."""
        # 'APEX GAME ENGINE' text
        title_font = QFont("Segoe UI", 18, QFont.Weight.Bold)
        painter.setFont(title_font)
        painter.setPen(QColor("#00BFFF"))

        title_rect = QRectF(0, 240, w, 40)
        painter.drawText(title_rect, Qt.AlignmentFlag.AlignCenter, "APEX GAME ENGINE")

        # Version text
        version_font = QFont("Segoe UI", 12)
        painter.setFont(version_font)
        painter.setPen(QColor("#7B2FBE"))

        version_rect = QRectF(0, 278, w, 30)
        painter.drawText(version_rect, Qt.AlignmentFlag.AlignCenter, "v1.0")

    def _draw_loading_bar(self, painter: QPainter, w: int, h: int):
        """Draw the animated loading bar at the bottom."""
        bar_width = 500
        bar_height = 4
        bar_x = (w - bar_width) / 2
        bar_y = h - 40

        # Track background
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 30, 50))
        painter.drawRoundedRect(QRectF(bar_x, bar_y, bar_width, bar_height), 2, 2)

        # Filled portion
        if self._progress > 0:
            fill_width = bar_width * self._progress
            gradient = QLinearGradient(QPointF(bar_x, 0), QPointF(bar_x + bar_width, 0))
            gradient.setColorAt(0, QColor("#00BFFF"))
            gradient.setColorAt(1, QColor("#7B2FBE"))
            painter.setBrush(QBrush(gradient))
            painter.drawRoundedRect(QRectF(bar_x, bar_y, fill_width, bar_height), 2, 2)

            # Glow on the tip of the progress bar
            if fill_width > 4:
                tip_glow = QRadialGradient(
                    QPointF(bar_x + fill_width, bar_y + bar_height / 2), 12
                )
                tip_glow.setColorAt(0, QColor(0, 191, 255, 80))
                tip_glow.setColorAt(1, QColor(0, 191, 255, 0))
                painter.setBrush(QBrush(tip_glow))
                painter.drawEllipse(
                    QPointF(bar_x + fill_width, bar_y + bar_height / 2), 12, 12
                )

    def showEvent(self, event):
        super().showEvent(event)
        # Start animation once the widget is shown
        QTimer.singleShot(100, self.start_animation)


def show_splash(callback):
    """
    Convenience function to show the splash screen.
    Calls `callback` when the splash animation is complete.
    """
    splash = SplashScreen()
    splash.finished.connect(callback)
    splash.show()
    return splash
