"""Render the application's own vector icon as a Windows multi-resolution ICO."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QApplication
from PIL import Image
import io

app = QApplication([])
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
