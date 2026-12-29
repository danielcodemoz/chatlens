"""Render the application's own vector icon as a Windows multi-resolution ICO."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication
from PIL import Image
import io

# The offscreen Qt plugin can lack native Windows typefaces.
import os
import sys
from PySide6.QtGui import QFontDatabase, QFontMetrics
if sys.platform == "win32":
    os.environ["QT_QPA_PLATFORM"] = "windows"
app = QApplication([])
if sys.platform == "win32":
    assert "Segoe UI" in QFontDatabase.families(), "Missing Windows font database"
root = Path(__file__).resolve().parents[1]
renderer = QSvgRenderer(str(root / "chatlens" / "qml" / "logo.svg"))
if not renderer.isValid():
    raise RuntimeError("Invalid application SVG")
img = QImage(256, 256, QImage.Format_ARGB32)
img.fill(Qt.transparent)
painter = QPainter(img)
painter.setRenderHint(QPainter.Antialiasing)
renderer.render(painter)
painter.end()
png = root / "packaging" / "logo-render.png"
if not img.save(str(png)):
    raise RuntimeError("Could not render logo")
with Image.open(png) as image:
    image.save(root / "packaging" / "ChatLens.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])


# Native Inno wizard surfaces, at 3x resolution for high DPI displays.
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QFont, QLinearGradient

folder = root / "packaging"
art = QImage(str(root / "chatlens/qml/archive-pt.webp"))
assert not art.isNull()
panel = QImage(492, 942, QImage.Format_RGB32)
brush = QLinearGradient(0, 0, 492, 942)
brush.setColorAt(0, QColor("#0a2143"))
brush.setColorAt(.63, QColor("#174bd2"))
brush.setColorAt(1, QColor("#092866"))
panel.fill(Qt.white)
p = QPainter(panel)
p.setRenderHint(QPainter.Antialiasing)
p.setRenderHint(QPainter.SmoothPixmapTransform)
p.fillRect(panel.rect(), brush)
p.setPen(QColor("#4776d4"))
for r in range(185, 360, 32):
    p.drawEllipse(246-r, 469-r, r*2, r*2)
renderer.render(p, QRectF(59, 85, 85, 85))
p.setPen(Qt.white)
font = QFont("Segoe UI")
font.setBold(True)
font.setPixelSize(52)
p.setFont(font)
assert all(QFontMetrics(font).inFont(c) for c in "ChatLens DanielPro / Windows")
p.drawText(163, 143, "ChatLens")
p.drawImage(QRectF(13, 263, 492, 413), art)
p.fillRect(61, 795, 60, 7, QColor("#ff8748"))
p.setPen(QColor("#9fffee"))
font.setPixelSize(30)
p.setFont(font)
p.drawText(60, 856, "DanielPro   /   Windows")
p.end()
assert panel.save(str(folder / "folio.bmp"))
badge = QImage(165, 165, QImage.Format_RGB32)
badge.fill(Qt.white)
p = QPainter(badge)
renderer.render(p, QRectF(10,10,145,145))
p.end()
assert badge.save(str(folder / "badge.bmp"))
