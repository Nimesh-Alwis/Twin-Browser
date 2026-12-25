from orbit_icons import action_button
import os
import json
import shutil
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QLabel, QComboBox, QFileDialog, QColorDialog, QMessageBox, QApplication)
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QColor
from path_utils import get_data_path

CONFIG_FILE = get_data_path("theme_config.json")

PRESETS = {
    "Orbit": {
        "bg": "#0b1017",
        "card": "#111923",
        "input": "#1c2632",
        "accent": "#62e6e0",
        "highlight": "#97f4ee",
        "text": "#eef4fa",
        "wallpaper": "orbit"
    },
    "Vivaldi Sunset": {
        "bg": "#140b24",
        "card": "#23143c",
        "input": "#261642",
        "accent": "#a855f7",
        "highlight": "#c084fc",
        "text": "#f3e8ff",
        "wallpaper": "purple_sunset_wallpaper.png"
    },
    "Cyberpunk Blue": {
        "bg": "#0b132b",
        "card": "#1c2541",
        "input": "#243256",
        "accent": "#00f5d4",
        "highlight": "#4cc9f0",
        "text": "#e0fbfc",
        "wallpaper": "cyber"
    },
    "Emerald Hacker": {
        "bg": "#06140e",
        "card": "#0f291e",
        "input": "#173c2c",
        "accent": "#10b981",
        "highlight": "#34d399",
        "text": "#d1fae5",
        "wallpaper": "aurora"
    },
    "Sunset Rose Gold": {
        "bg": "#1c0d18",
        "card": "#2e1528",
        "input": "#3e1d37",
        "accent": "#f43f5e",
        "highlight": "#fb7185",
        "text": "#ffe4e6",
        "wallpaper": "purple_sunset_wallpaper.png"
    }
}

class ThemeManager:
    @staticmethod
    def load_config():
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return {**PRESETS["Orbit"], **json.load(f)}
            except Exception:
                pass
        return PRESETS["Orbit"].copy()

    @staticmethod
    def save_config(config_data):
        try:
            with open(CONFIG_FILE, "w") as f:
                json.dump(config_data, f, indent=4)
        except Exception as e:
            print(f"Error saving theme config: {e}")

    @staticmethod
    def generate_qss(config):
        colors = {**PRESETS["Orbit"], **config}
        bg, card, field, accent, text = (
            colors[key] for key in ("bg", "card", "input", "accent", "text"))
        return f"""
        QWidget {{ color: {text}; background: {bg}; font: 13px "Segoe UI";
                   selection-background-color: {accent}; selection-color: #071215; }}
        QLabel, QCheckBox, QRadioButton {{ background: transparent; }}
        QToolTip {{ color: {text}; background: {field}; border: 1px solid #394552; padding: 5px; }}
        QPushButton, QToolButton, QComboBox, QLineEdit, QKeySequenceEdit {{
            background: {field}; border: 1px solid rgba(170,200,224,26);
            border-radius: 8px; padding: 7px 11px;
        }}
        QPushButton:hover, QToolButton:hover, QComboBox:hover {{ background: #293743; }}
        QPushButton:pressed, QPushButton:checked, QToolButton:pressed {{
            background: #18373c; color: {accent};
        }}
        QPushButton:disabled, QLineEdit:disabled {{ color: #8494a6; }}
        QPushButton:focus, QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus,
        QComboBox:focus, QKeySequenceEdit:focus {{ border: 1px solid {accent}; }}
        QMenu, QComboBox QAbstractItemView {{ background: {card}; padding: 6px; border: 1px solid #384350; }}
        QMenu::item {{ padding: 7px 12px; border-radius: 5px; }}
        QMenu::item:selected {{ background: {field}; }}
        QComboBox::drop-down {{ border: none; width: 22px; }}
        QFrame[class="ai-card"] {{ background: {card}; border: 1px solid #2a3541; border-radius: 12px; }}
        QLabel#category, QLabel#heading {{ color: {accent}; font-weight: 600; }}
        QLabel#heading {{ font-size: 17px; }}
        QLabel#secondary {{ color: #a6b6c7; font-size: 12px; }}
        QPushButton#primary {{ background: {accent}; color: #071215; font-weight: 600; }}
        QPushButton#primary:hover {{ background: {colors["highlight"]}; }}
        QPushButton[class="launch-btn"] {{ color: {accent}; }}
        QAbstractItemView, QTextEdit, QPlainTextEdit, QTextBrowser {{
            background: {card}; alternate-background-color: {field}; border: 1px solid #293541;
            border-radius: 9px; padding: 5px; gridline-color: #28343f;
        }}
        QTableCornerButton::section, QHeaderView::section {{
            background: {field}; color: #c1cfdd; padding: 7px; border: none; font-weight: 600;
        }}
        QListWidget::item {{ padding: 7px; border-radius: 5px; }}
        QSplitter::handle {{ background: {field}; width: 5px; }}
        QSplitter::handle:hover {{ background: {accent}; }}
        QScrollArea, QStackedWidget, QTabWidget::pane {{ border: none; }}
        QScrollBar:vertical {{ background: transparent; width: 7px; margin: 0; }}
        QScrollBar::handle:vertical {{ background: #40505f; border-radius: 3px; min-height: 27px; }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
        QProgressBar {{ background: {field}; border: none; text-align: center; }}
        QProgressBar::chunk {{ background: {accent}; }}
        #sidebar, #railGap, #tools, #sidebar QScrollArea, #sidebar QScrollArea > QWidget, #strip, QTabBar {{
            background: {card};
        }}
        #navigation {{ background: {field}; border-bottom: 1px solid rgba(161,187,210,22); }}
        QLineEdit#address {{ background: {bg}; padding: 3px 9px; min-height: 28px; border-radius: 11px; }}
        QPushButton#iconButton, QPushButton#closeTab, QPushButton#railButton,
        #tools QPushButton, QTabBar QToolButton {{
            background: transparent; border: 0; padding: 0; border-radius: 8px;
        }}
        QPushButton#iconButton::menu-indicator {{ image: none; width: 0; }}
        QPushButton#railButton:!flat {{ text-align: left; padding-left: 10px; }}
        #tools QPushButton {{ text-align: left; padding: 6px 10px; color: #c2ceda; }}
        #tools QLabel#section {{ color: #91a3b9; padding: 12px 8px 4px; font: 600 11px "Segoe UI"; }}
        QPushButton#iconButton:hover, QPushButton#railButton:hover, #tools QPushButton:hover,
        QPushButton#closeTab:hover, QTabBar QToolButton:hover {{ background: rgba(173,207,240,28); }}
        QPushButton#railButton:checked {{ background: #18373c; color: {accent}; }}
        QPushButton#iconButton:focus, QPushButton#railButton:focus, #tools QPushButton:focus {{
            border: 1px solid {accent};
        }}
        QTabBar::tab {{
            background: transparent; color: #a4b2c4; border-top-left-radius: 10px;
            border-top-right-radius: 10px; padding: 7px 10px; margin: 6px 2px 0 0;
            min-width: 104px; max-width: 188px; min-height: 22px;
        }}
        QTabBar::tab:!selected:hover {{ background: rgba(173,207,240,14); }}
        QTabBar::tab:selected {{ background: {field}; color: {text}; font-weight: 600; }}
        QTabBar QToolButton {{ background: {card}; width: 24px; }}
        """


class ThemeDialog(QWidget):
    theme_updated_signal = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Twin Browser · Appearance")
        self.resize(520, 560)

        self.current_config = ThemeManager.load_config()

        # UI Components
        self.preset_label = QLabel("Theme")
        self.preset_label.setObjectName("heading")
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(list(PRESETS.keys()))
        current = next((name for name, preset in PRESETS.items()
                        if preset == self.current_config), "")
        self.preset_combo.setPlaceholderText("Custom")
        self.preset_combo.setCurrentIndex(self.preset_combo.findText(current))
        self.preset_combo.currentTextChanged.connect(self.apply_preset)

        # Custom Colors Section
        self.color_sec_label = QLabel("Colors")
        self.color_sec_label.setObjectName("heading")
        
        self.bg_btn = QPushButton("Background")
        self.bg_btn.clicked.connect(lambda: self.pick_color("bg"))

        self.card_btn = QPushButton("Sidebar and cards")
        self.card_btn.clicked.connect(lambda: self.pick_color("card"))

        self.accent_btn = QPushButton("Accent")
        self.accent_btn.clicked.connect(lambda: self.pick_color("accent"))

        # Wallpaper Section
        self.wp_sec_label = QLabel("New tab background")
        self.wp_sec_label.setObjectName("heading")
        self.wp_path_label = QLabel(f"Current: {os.path.basename(self.current_config.get('wallpaper', 'Default'))}")
        self.wp_path_label.setObjectName("secondary")

        self.browse_wp_btn = action_button("Choose image", "folder")
        self.browse_wp_btn.clicked.connect(self.browse_wallpaper)

        # Save Button
        self.save_btn = QPushButton("Apply theme")
        self.save_btn.setObjectName("primary")
        self.save_btn.clicked.connect(self.save_and_apply)

        # Layout
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(self.preset_label)
        layout.addWidget(self.preset_combo)

        layout.addSpacing(10)
        layout.addWidget(self.color_sec_label)
        layout.addWidget(self.bg_btn)
        layout.addWidget(self.card_btn)
        layout.addWidget(self.accent_btn)

        layout.addSpacing(10)
        layout.addWidget(self.wp_sec_label)
        layout.addWidget(self.wp_path_label)
        layout.addWidget(self.browse_wp_btn)

        layout.addStretch()
        layout.addWidget(self.save_btn)

        self.setLayout(layout)

    def apply_preset(self, preset_name):
        if preset_name in PRESETS:
            self.current_config = PRESETS[preset_name].copy()
            self.wp_path_label.setText(f"Current: {os.path.basename(self.current_config.get('wallpaper', 'Default'))}")

    def pick_color(self, key):
        current_hex = self.current_config.get(key, "#140b24")
        color = QColorDialog.getColor(QColor(current_hex), self, f"Select {key.upper()} Color")
        if color.isValid():
            self.current_config[key] = color.name()
            if key == "accent":
                self.current_config["highlight"] = color.lighter(120).name()
            elif key == "bg":
                self.current_config["input"] = color.lighter(130).name()

    def browse_wallpaper(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select Local Wallpaper Image", 
            "", 
            "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if file_path:
            # Copy wallpaper to workspace for reliable loading
            ext = os.path.splitext(file_path)[1]
            dest_name = f"custom_wallpaper{ext}"
            dest_path = get_data_path(dest_name)
            try:
                shutil.copy(file_path, dest_path)
                self.current_config["wallpaper"] = dest_path
                self.wp_path_label.setText(f"Current Local Wallpaper: {os.path.basename(file_path)}")
                QMessageBox.information(self, "Wallpaper Updated", f"Selected local wallpaper: {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to set wallpaper: {e}")

    def save_and_apply(self):
        ThemeManager.save_config(self.current_config)
        self.theme_updated_signal.emit(self.current_config)
        QMessageBox.information(self, "Success", "Theme and Wallpaper saved successfully!")
