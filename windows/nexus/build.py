"""Build the standalone Windows x64 NEXUS preview without changing Orbit."""
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import os

from PyQt6.QtCore import QByteArray, QBuffer, QIODevice, Qt
from PyQt6.QtGui import QGuiApplication, QImage, QPainter, QColor
from PyQt6.QtSvg import QSvgRenderer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = ROOT / "build" / "nexus-preview"
VERSION = "5.0.0"
PREVIEW = 1


def make_icon(path):
    """Use the browser's vector mark at native Windows icon sizes."""
    sys.path.insert(0, str(ROOT))
    from orbit_icons import PATHS

    svg = QSvgRenderer(('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 30 30">'
                        f'<path fill="#51e8ff" d="{PATHS["twin"]}"/></svg>').encode())
    sizes = [16, 24, 32, 48, 64, 128, 256]
    offset = 6 + 16 * len(sizes)
    header = bytearray(struct.pack("<HHH", 0, 1, len(sizes)))
    data = bytearray()
    for size in sizes:
        image = QImage(size, size, QImage.Format.Format_ARGB32)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#0b111a"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, size, size, size / 5, size / 5)
        svg.render(painter)
        painter.end()
        png = QByteArray()
        buffer = QBuffer(png)
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        if not image.save(buffer, "PNG"):
            raise RuntimeError("Could not render the NEXUS icon")
        header.extend(struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0,
                                  1, 32, len(png), offset + len(data)))
        data.extend(bytes(png))
    path.write_bytes(header + data)


def build():
    if sys.platform != "win32" or sys.maxsize <= 2**32:
        raise SystemExit("Use 64-bit Python on Windows.")
    WORK.mkdir(parents=True, exist_ok=True)
    application = QGuiApplication(sys.argv)
    make_icon(WORK / "nexus.ico")
    numbers = (*map(int, VERSION.split(".")), PREVIEW)
    resource = WORK / "version.txt"
    resource.write_text(f"""VSVersionInfo(
        ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}, mask=63,
            flags=2, OS=0x40004, fileType=1, subtype=0, date=(0,0)),
        kids=[StringFileInfo([StringTable('040904B0', [
            StringStruct('CompanyName','TwinBrowser'),
            StringStruct('FileDescription','Twin Browser NEXUS Preview'),
            StringStruct('FileVersion','{VERSION}.{PREVIEW}'),
            StringStruct('OriginalFilename','TwinNexus.exe'),
            StringStruct('ProductName','Twin Browser NEXUS'),
            StringStruct('ProductVersion','{VERSION} Preview {PREVIEW}')
        ])]), VarFileInfo([VarStruct('Translation',[1033,1200])])])""", encoding="utf-8")
    subprocess.run([
        sys.executable, "-m", "PyInstaller", "--onedir", "--windowed", "--noupx",
        "--name", "TwinNexus", "--icon", WORK / "nexus.ico", "--version-file", resource,
        "--workpath", WORK, "--specpath", WORK, "--distpath", ROOT / "dist" / "nexus-preview",
        "--hidden-import", "PyQt6.QtQuickControls2", "--hidden-import", "PyQt6.QtWebEngineCore",
        "--add-data", f"{ROOT / 'nexus' / '*.qml'};nexus",
        "--add-data", f"{ROOT / 'nexus' / 'horizon.png'};nexus",
        ROOT / "nexus_preview.py"
    ], cwd=ROOT, check=True)
    compiler = shutil.which("ISCC.exe") or next((p for p in (
        Path(os.environ["LOCALAPPDATA"]) / "Programs/Inno Setup 6/ISCC.exe",
        Path(os.environ["ProgramFiles(x86)"]) / "Inno Setup 6/ISCC.exe"
    ) if p.is_file()), None)
    if not compiler:
        raise SystemExit("Install Inno Setup 6 or add ISCC.exe to PATH.")
    subprocess.run([compiler, f"/DVersion={VERSION}", f"/DPreview={PREVIEW}",
                    HERE / "setup.iss"], cwd=ROOT, check=True)


if __name__ == "__main__":
    build()
