"""Painted wood, cream panel and controls for the two installer languages."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QCheckBox, QFrame, QLabel, QPushButton
from target import ROOT

STYLE = """
QWidget { color: #533822; font: 14px "Segoe UI", "Microsoft YaHei UI"; }
QFrame#window { background: #8f481a; }
QLabel, QCheckBox { background: transparent; }
QLabel#brand { font-size: 20px; font-weight: 700; color: #53351e; }
QLabel#hint { color: #816545; font-size: 13px; }
QLabel#field { font-weight: 600; font-size: 16px; }
QLabel#edition { color: #846437; font-size: 13px; }
QFrame#languages { background: #eddfbd; border: 1px solid #d6bd8c; border-radius: 16px; }
QLineEdit,QPlainTextEdit { border: 1px solid #d9b97d; border-top: 2px solid #cca568;
    background: #fffef8; border-radius: 9px; padding: 6px 12px; selection-background-color: #398358; }
QLineEdit:focus { border: 2px solid #589342; padding: 6px 11px; }
QLineEdit:disabled { background: #f5eedb; color: #80694b; }
QPlainTextEdit { font: 13px Consolas; background: #fffbed; border-radius: 0; }
QPushButton { background: transparent; border: 0; padding: 4px 6px; color: #47652d; font-weight: 600; }
QPushButton:hover { color: #8e4910; }
QPushButton:focus { border: 1px solid #ae8843; border-radius: 6px; }
QPushButton#lang { color: #75522b; font-size: 13px; padding: 3px 11px; border-radius: 13px; }
QPushButton#lang:checked { background: #397649; color: white; }
QProgressBar { background: #e5d4ad; border: 1px solid #c9aa70; border-radius: 5px; }
QProgressBar::chunk { background: #60a63b; border-radius: 4px; }
QCheckBox { spacing: 7px; }
QCheckBox::indicator { width: 19px; height: 19px; background: transparent; }
"""


class Banner(QFrame):
    def __init__(self):
        super().__init__()
        self.art = QPixmap(str(ROOT / "assets/trio-of-towns.jpg"))
        self.setFixedHeight(264)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        if not self.art.isNull():
            h = self.art.width() * self.height() / self.width()
            src = QRectF(0, self.art.height() - h, self.art.width(), h)
            p.drawPixmap(QRectF(self.rect()), self.art, src)


class Board(QFrame):
    def __init__(self):
        super().__init__()
        self.art = QPixmap(str(ROOT / "assets/installer-wood.png"))

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        p.drawPixmap(self.rect(), self.art)
        p.fillRect(0, 0, self.width(), 3, QColor("#8e4a1d"))
        p.fillRect(0, 3, self.width(), 2, QColor("#ffcc6d"))


def gradient(rect, top, bottom):
    g = QLinearGradient(rect.topLeft(), rect.bottomLeft())
    g.setColorAt(0, QColor(top))
    g.setColorAt(1, QColor(bottom))
    return g


class Panel(QFrame):
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -5)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(91, 42, 10, 120))
        p.drawRoundedRect(r.translated(0, 4), 19, 19)
        p.setPen(QPen(QColor("#a15c20"), 2))
        p.setBrush(gradient(r, "#fffdf1", "#fff4d5"))
        p.drawRoundedRect(r, 19, 19)
        p.setPen(QPen(QColor("#ebcb8d"), 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r.adjusted(5, 5, -5, -5), 14, 14)


class FieldIcon(QLabel):
    def __init__(self, folder):
        super().__init__()
        self.folder = folder
        self.setFixedSize(26, 26)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor("#915120"), 1.5))
        if self.folder:
            p.setBrush(QColor("#e99832"))
            p.drawRoundedRect(QRectF(2, 5, 10, 10), 2, 2)
            p.drawRoundedRect(QRectF(2, 8, 21, 13), 2, 2)
            p.setBrush(QColor("#fffaf0"))
            p.drawRect(QRectF(5, 9, 16, 7))
            path = QPainterPath()
            path.moveTo(3, 21)
            path.lineTo(5, 12)
            path.lineTo(25, 12)
            path.lineTo(23, 21)
            path.closeSubpath()
            p.setBrush(gradient(path.boundingRect(), "#ffe287", "#ffb237"))
            p.drawPath(path)
        else:
            p.setBrush(QColor("#74966b"))
            p.setPen(QPen(QColor("#344e35"), 1.6))
            p.drawRoundedRect(QRectF(4, 2, 18, 22), 3, 3)
            p.setBrush(QColor("#fff3cc"))
            p.drawRoundedRect(QRectF(7, 4.5, 12, 11), 1.5, 1.5)
            p.setPen(QPen(QColor("#ffde7c"), 1.6))
            for x in (8, 11, 14, 17):
                p.drawLine(x, 18, x, 21)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#699a34"))
            p.drawEllipse(QRectF(9, 8, 5, 4))
            p.drawEllipse(QRectF(13, 6, 4, 5))


class ShortcutBox(QCheckBox):
    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(0, (self.height()-19)/2)
        p.setBrush(QColor("#46854a" if self.isChecked() else "#fffef6"))
        p.setPen(QPen(QColor("#31643a" if self.isChecked() else "#bd9761"), 1.4))
        p.drawRoundedRect(QRectF(1, 1, 17, 17), 5, 5)
        if self.isChecked():
            p.setPen(QPen(QColor("white"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(5, 10, 8, 13)
            p.drawLine(8, 13, 14, 6)


class ActionButton(QPushButton):
    def __init__(self, primary=False):
        super().__init__()
        self.primary = primary
        self.setFixedSize(258 if primary else 100, 60 if primary else 42)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        main = self.primary
        radius = 26 if main else 11
        edge, shade, top, low, ink = (
            ("#613a13", "#1b5834", "#72bb45", "#2c8243", "#ffffff") if main else
            ("#bd7822", "#d89129", "#fff19c", "#ffca55", "#654019"))
        if not self.isEnabled():
            edge, shade, top, low, ink = "#a38760", "#a89071", "#f0e3ca", "#dac6a6", "#715d44"
        r = QRectF(self.rect()).adjusted(2, 2, -2, -6)
        p.setPen(QPen(QColor(edge), 2 if main else 1.4))
        p.setBrush(QColor(shade))
        p.drawRoundedRect(r.translated(0, 3), radius, radius)
        if self.isDown():
            r.translate(0, 3)
        if self.underMouse() and self.isEnabled():
            top, low = QColor(top).lighter(110), QColor(low).lighter(110)
        p.setBrush(gradient(r, top, low))
        p.drawRoundedRect(r, radius, radius)
        p.setPen(QPen(QColor("#fff5b3" if main else "#fff7cc"), 2 if main else 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(r.adjusted(2, 2, -2, -2), radius-2, radius-2)
        if self.hasFocus():
            p.setPen(QPen(QColor("#493825"), 1))
            p.drawRoundedRect(r.adjusted(5, 5, -5, -5), radius-5, radius-5)
        font = self.font()
        font.setPixelSize(20 if main else 15)
        font.setBold(True)
        p.setFont(font)
        if main:
            p.setPen(QColor("#266037" if self.isEnabled() else shade))
            p.drawText(r.translated(0, 1.5), Qt.AlignmentFlag.AlignCenter, self.text())
            p.setPen(QPen(QColor("#fff6b4"), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            for dx in (0, 6):
                cx, cy = r.right()-37+dx, r.center().y()
                p.drawLine(QPointF(cx, cy-5), QPointF(cx+4, cy))
                p.drawLine(QPointF(cx+4, cy), QPointF(cx, cy+5))
        p.setPen(QColor(ink))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, self.text())
