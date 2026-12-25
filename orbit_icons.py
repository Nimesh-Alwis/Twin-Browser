"""Local vector artwork for Twin. Render at 2x for high-DPI displays."""
from functools import lru_cache

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QPainter, QPixmap
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QPushButton

PATHS = {
    "twin": "M2 5H13L10 9H8V19L4 21V9H2Z M15 5H23L21 9H18V19L14 21V9H12Z",
    "panel": "M4 3H20Q22 3 22 5V19Q22 21 20 21H4Q2 21 2 19V5Q2 3 4 3Z M9 3V21",
    "back": "M20 12H4M11 5L4 12L11 19",
    "forward": "M4 12H20M13 5L20 12L13 19",
    "reload": "M20 10A8 8 0 1 0 19 16M20 4V10H14",
    "home": "M3 10L12 3L21 10V20H15V14H9V20H3Z",
    "split": "M4 4H20Q22 4 22 6V18Q22 20 20 20H4Q2 20 2 18V6Q2 4 4 4Z M12 4V20",
    "plus": "M12 4V20M4 12H20",
    "close": "M6 6L18 18M6 18L18 6",
    "star": "M12 2L15 8.5L22 9.5L17 14.5L18.3 21.5L12 18L5.7 21.5L7 14.5L2 9.5L9 8.5Z",
    "bookmark": "M6 3H18V21L12 17L6 21Z",
    "download": "M12 3V15M7 10L12 15L17 10M3 15V20H21V15",
    "spark": "M10 4Q11 12 19 13Q11 14 10 22Q9 14 1 13Q9 12 10 4Z M19 2V8M16 5H22",
    "grid": "M3 3H10V10H3Z M14 3H21V10H14Z M3 14H10V21H3Z M14 14H21V21H14Z",
    "shield": "M12 2L21 6V11Q21 18 12 22Q3 18 3 11V6Z M8 12L11 15L16 9",
    "settings": "M3 7H6M12 7H21M3 17H12M18 17H21 M6 7a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M12 17a3 3 0 1 0 6 0a3 3 0 1 0 -6 0",
    "screen": "M3 4H21V17H3Z M12 17V21M8 21H16",
    "key": "M2 5H22V19H2Z M6 9H6.1M10 9H10.1M14 9H14.1M18 9H18.1M7 15H17",
    "private": "M3 12H21M6 12L9 4L12 5L15 4L18 12 M4 18a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M14 18a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M10 18H14",
    "game": "M7 6H17Q21 6 22 18Q21 22 16 16H8Q3 22 2 18Q3 6 7 6Z M6 11H10M8 9V13M16 12H16.2M18 10H18.2",
    "search": "M3 10a7 7 0 1 0 14 0a7 7 0 1 0 -14 0 M15 15L21 21",
    "swap": "M3 7H21L17 3M21 17H3L7 21",
    "folder": "M2 5H10L12 8H22V20H2Z",
    "trash": "M3 6H21M9 6V3H15V6M5 6L7 21H17L19 6M10 10V17M14 10V17",
    "save": "M4 3H17L21 7V21H3V3Z M8 3V9H16V3M8 21V14H16V21",
    "launch": "M5 19L19 5M7 5H19V17",
    "orbit": "M4 12a8 8 0 1 0 16 0a8 8 0 1 0 -16 0 M4 13C-7 26 27 12 22 6Q21 5 19 6",
}


@lru_cache(maxsize=128)
def icon(name, color="#b9c7d6"):
    paint = f'fill="{color}"' if name == "twin" else f'fill="none" stroke="{color}"'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
           f'<path {paint} stroke-width="1.7" stroke-linecap="round" '
           f'stroke-linejoin="round" d="{PATHS[name]}"/></svg>')
    renderer = QSvgRenderer(svg.encode())
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


def action_button(label, glyph):
    button = QPushButton(icon(glyph), label)
    button.setIconSize(QSize(16, 16))
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    return button
