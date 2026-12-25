"""Run the standalone Twin NEXUS design preview. Orbit's main.py stays intact."""
import sys
from pathlib import Path
from urllib.parse import quote_plus, urlsplit

import psutil
from PyQt6.QtCore import QObject, Qt, QUrl, QSize, pyqtSlot
from PyQt6.QtGui import QColor, QGuiApplication, QImage, QPainter
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtQuick import QQuickImageProvider
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWebEngineQuick import QtWebEngineQuick

from orbit_icons import PATHS, icon


ROOT = Path(__file__).resolve().parent / "nexus"

GLYPHS = {
    **PATHS,
    "minus": "M5 12H19",
    "square": "M5 5H19V19H5Z",
    "code": "M7 7L2 12L7 17M17 7L22 12L17 17M14 4L10 20",
    "focus": "M8 3H3V8M16 3H21V8M3 16V21H8M21 16V21H16M9 12a3 3 0 1 0 6 0a3 3 0 1 0 -6 0",
    "mute": "M3 9H7L12 5V19L7 15H3Z M16 9L22 15M16 15L22 9",
    "volume": "M3 9H7L12 5V19L7 15H3Z M16 8Q20 12 16 16M19 5Q25 12 19 19",
    "chevron": "M6 9L12 15L18 9",
    "lock": "M5 10H19V21H5Z M8 10V7A4 4 0 0 1 16 7V10M12 14V17",
    "cpu": "M5 5H19V19H5Z M9 9H15V15H9Z M9 2V5M15 2V5M9 19V22M15 19V22M2 9H5M2 15H5M19 9H22M19 15H22",
    "memory": "M2 6H22V17H2Z M5 10V13M9 10V13M13 10V13M17 10V13M6 17V20M12 17V20M18 17V20",
    "youtube": "M3 5Q12 3.5 21 5Q24 12 21 19Q12 20.5 3 19Q0 12 3 5Z M10 9V15L15 12Z",
    "twitch": "M3 2H22V15L16 21H12L8 24V21H3Z M6 4V17H10V20L13 17H17L20 14V4Z M10 7H12V13H10Z M15 7H17V13H15Z",
    "discord": "M5 5Q7 4 9 4L10 6H14L15 4Q17 4 19 5Q23 10 23 18L18 20L16 18Q18 17 19 16Q12 19 5 16L8 18L6 20L1 18Q1 10 5 5Z M6.5 12a2 2.4 0 1 0 4 0a2 2.4 0 1 0 -4 0 M13.5 12a2 2.4 0 1 0 4 0a2 2.4 0 1 0 -4 0",
    "steam": "M2 13L8 16L13 9M9 19L17 13M12 9a5 5 0 1 0 10 0a5 5 0 1 0 -10 0 M15 9a2 2 0 1 0 4 0a2 2 0 1 0 -4 0 M6 17a3 3 0 1 0 6 0a3 3 0 1 0 -6 0",
    "github": "M9 21V18Q8 16 11 15Q3 15 4 8L4 4L8 5Q12 3 16 5L20 4V8Q21 15 13 15Q16 16 15 18V21M9 19C5 20 6 16 3 16",
    "book": "M2 5Q7 3 12 6Q17 3 22 5V20Q17 18 12 21Q7 18 2 20Z M12 6V21",
    "clock": "M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0 M12 6V12L16 14",
    "terminal": "M4 6L10 12L4 18M12 18H20",
    "reddit": "M5 11Q1 8 2 13L4 15C4 23 20 23 20 15L22 13Q23 8 19 11Q12 7 5 11M12 9L14 4L18 5M9 14H9.2M15 14H15.2M10 17Q12 18 14 17",
}


class Symbols(QQuickImageProvider):
    def __init__(self):
        super().__init__(QQuickImageProvider.ImageType.Image)

    def requestImage(self, image_id, requestedSize):
        key, _, hex_color = image_id.partition("/")
        color = QColor("#" + hex_color).name()
        paint = (f'fill="{color}" fill-rule="evenodd"' if key in
                 {"twin", "youtube", "twitch", "discord"} else
                 f'fill="none" stroke="{color}" stroke-width="1.65"')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
               f'<path {paint} stroke-linecap="round" stroke-linejoin="round" '
               f'd="{GLYPHS[key]}"/></svg>')
        surface = QImage(96, 96, QImage.Format.Format_ARGB32_Premultiplied)
        surface.fill(Qt.GlobalColor.transparent)
        painter = QPainter(surface)
        QSvgRenderer(svg.encode()).render(painter)
        painter.end()
        return surface, QSize(96, 96)


class Desktop(QObject):
    def __init__(self):
        super().__init__()
        psutil.cpu_percent()

    @pyqtSlot(result="QVariantList")
    def usage(self):
        return [round(psutil.cpu_percent()), round(psutil.virtual_memory().percent)]

    @pyqtSlot(str, result=str)
    def address(self, value):
        value = value.strip()
        if not value:
            return ""
        try:
            candidate = value if "://" in value else "https://" + value
            parts = urlsplit(candidate)
            host = parts.hostname or ""
            if (parts.scheme in ("https", "http") and not any(c.isspace() for c in host)
                    and (host == "localhost" or "." in host or ":" in host)
                    and not parts.username and not parts.password and QUrl(candidate).isValid()):
                return candidate
        except ValueError:
            pass
        return "https://www.google.com/search?q=" + quote_plus(value)


def run():
    QtWebEngineQuick.initialize()
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Twin NEXUS Preview")
    app.setWindowIcon(icon("twin", "#51e8ff"))
    engine = QQmlApplicationEngine()
    engine.addImageProvider("symbols", Symbols())
    desktop = Desktop()
    engine.rootContext().setContextProperty("desktop", desktop)
    engine.load(QUrl.fromLocalFile(str(ROOT / "Main.qml")))
    if not engine.rootObjects():
        return 1
    return app.exec()


if __name__ == "__main__":
    sys.exit(run())
