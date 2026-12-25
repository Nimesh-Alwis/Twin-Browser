import os
import sys
from urllib.parse import quote_plus
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, 
                             QMessageBox, QProgressBar, QLabel)
from PyQt6.QtGui import QShortcut, QKeySequence
from path_utils import get_data_path
from browser_engine import TwinEngine
from ui_components import NavigationBar, ToolsSidebar, BrowserTabs, icon_button
from orbit_icons import icon
from security_manager import SecurityManager
from site_scanner import SiteScanner
from snake_game import SnakeGame
from text_editor import PayloadNotebook
from bookmark_manager import BookmarkManager
from traffic_monitor import TrafficMonitor
from video_downloader import DownloadThread
from subdomain_finder import SubdomainDialog
from theme_manager import ThemeManager, ThemeDialog
from ad_blocker import AdBlockerInterceptor
from download_manager import DownloadManagerWidget
from split_screen import SplitScreenWidget
from script_injector import ScriptInjectorWidget
from ai_hub import AIHubWidget
from shortcut_manager import ShortcutManagerWidget, DEFAULT_SHORTCUTS
from proxy_manager import ProxyManager, ProxyConfigDialog
from cookie_manager import CookieManagerWidget
from encoder_decoder import EncoderDecoderWidget
from request_repeater import RequestRepeaterWidget
from tech_detector import TechDetectorWidget
from vuln_fuzzer import VulnFuzzerWidget


class TwinBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Twin Browser")
        self.theme_config = ThemeManager.load_config()
        app = QApplication.instance()
        app.setStyle("Fusion")
        app.setWindowIcon(icon("twin", self.theme_config["accent"]))
        app.setStyleSheet(ThemeManager.generate_qss(self.theme_config))

        # Core Security & Managers
        self.security = SecurityManager()
        self.scanner = SiteScanner()
        self.monitor = TrafficMonitor()
        self.adblock_interceptor = AdBlockerInterceptor(enabled=True)
        self.download_manager = DownloadManagerWidget()
        self.shortcut_manager_widget = ShortcutManagerWidget(main_window=self)
        self.proxy_manager = ProxyManager(host="127.0.0.1", port=8080)
        self.active_shortcuts = []

        # Left Collapsible Sidebar
        self.sidebar = ToolsSidebar()

        self.sidebar.set_accent(self.theme_config["accent"])
        self.tab_widget = BrowserTabs()
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.add_tab_btn = icon_button("plus", "New tab")
        self.add_tab_btn.clicked.connect(lambda: self.add_new_tab())
        strip = QWidget()
        strip.setObjectName("strip")
        tabs = QHBoxLayout(strip)
        tabs.setContentsMargins(8, 0, 8, 0)
        tabs.setSpacing(4)
        tabs.addWidget(self.tab_widget)
        tabs.addWidget(self.add_tab_btn)
        tabs.addStretch()

        # Create initial tab
        self.add_new_tab()

        # Single Clean Navigation Bar
        self.nav_bar = NavigationBar(self.current_engine())
        
        # Connect tab change signal after nav_bar is created
        self.tab_widget.currentChanged.connect(self.on_tab_changed)

        # Connect Sidebar Toggle Button
        self.nav_bar.sidebar_toggle_btn.clicked.connect(self.sidebar.toggle_sidebar)
        self.nav_bar.home_btn.clicked.connect(self.go_home)

        self.nav_bar.split_btn.clicked.connect(self.open_split_screen)
        self.nav_bar.bookmark_action.triggered.connect(self.add_bookmark)
        self.sidebar.home_btn.clicked.connect(self.go_home)
        self.nav_bar.address_bar.returnPressed.connect(self.secure_navigate)
        self.focus_address = QShortcut(QKeySequence("Ctrl+L"), self)
        self.focus_address.activated.connect(self.select_address)

        # Connect Sidebar Tools Action Buttons
        self.sidebar.proxy_btn.clicked.connect(self.toggle_proxy)
        self.sidebar.repeater_btn.clicked.connect(self.open_request_repeater)
        self.sidebar.cookie_manager_btn.clicked.connect(self.open_cookie_manager)
        self.sidebar.encoder_btn.clicked.connect(self.open_encoder_decoder)
        self.sidebar.tech_detector_btn.clicked.connect(self.open_tech_detector)
        self.sidebar.vuln_fuzzer_btn.clicked.connect(self.open_vuln_fuzzer)
        self.sidebar.ai_hub_btn.clicked.connect(self.open_ai_hub)
        self.sidebar.shortcuts_btn.clicked.connect(self.open_shortcut_manager)
        self.sidebar.adblock_btn.clicked.connect(self.toggle_adblocker)
        self.sidebar.split_view_btn.clicked.connect(self.open_split_screen)
        self.sidebar.incognito_btn.clicked.connect(lambda: self.add_new_tab(is_private=True))
        self.sidebar.script_injector_btn.clicked.connect(self.open_script_injector)
        self.sidebar.download_manager_btn.clicked.connect(self.open_download_manager)
        
        self.sidebar.scan_btn.clicked.connect(self.run_site_scan)
        self.sidebar.subdomain_btn.clicked.connect(self.run_subdomain_finder)
        self.sidebar.traffic_btn.clicked.connect(self.monitor.show)
        self.sidebar.notes_btn.clicked.connect(self.open_editor)
        self.sidebar.bookmark_btn.clicked.connect(self.add_bookmark)
        self.sidebar.view_bookmarks_btn.clicked.connect(self.show_bookmarks)
        self.sidebar.theme_btn.clicked.connect(self.open_theme_dialog)
        self.sidebar.download_btn.clicked.connect(self.start_video_download)
        self.sidebar.game_btn.clicked.connect(self.start_snake_game)
        
        self.p_bar = QProgressBar()
        self.speed_label = QLabel("Speed: 0 MB/s")
        self.p_bar.setVisible(False)
        self.speed_label.setVisible(False)
        
        self.setup_keyboard_shortcuts()

        content = QVBoxLayout()
        content.setContentsMargins(0, 0, 0, 0)
        content.setSpacing(0)
        content.addWidget(strip)
        content.addWidget(self.nav_bar)
        content.addWidget(self.tab_widget.pages, 1)
        content.addWidget(self.speed_label)
        content.addWidget(self.p_bar)
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.sidebar)
        layout.addLayout(content, 1)
        self.setCentralWidget(container)
        self.current_engine().setFocus()
        self.resize(1180, 800)

    def select_address(self):
        self.nav_bar.address_bar.setFocus()
        self.nav_bar.address_bar.selectAll()

    def setup_keyboard_shortcuts(self):
        # Clear existing shortcuts
        for sc in self.active_shortcuts:
            sc.setEnabled(False)
            sc.deleteLater()
        self.active_shortcuts.clear()

        user_shortcuts = self.shortcut_manager_widget.load_shortcuts()
        
        action_map = {
            "Open ALL AI Hub": self.open_ai_hub,
            "Open Shortcut Manager": self.open_shortcut_manager,
            "New Tab": lambda: self.add_new_tab(),
            "Close Current Tab": self.close_current_tab,
            "New Incognito Tab": lambda: self.add_new_tab(is_private=True),
            "Reload Page": self.reload_current_tab,
            "Add Bookmark": self.add_bookmark,
            "Open Download Manager": self.open_download_manager,
            "Open Split Screen": self.open_split_screen,
            "Open Script Injector": self.open_script_injector,
            "Open Payload Notes": self.open_editor,
            "Open Traffic Monitor": self.monitor.show
        }

        for action_name, key_str in user_shortcuts.items():
            handler = action_map.get(action_name)
            if handler and key_str:
                sc = QShortcut(QKeySequence(key_str), self)
                sc.activated.connect(handler)
                self.active_shortcuts.append(sc)

    def current_engine(self):
        widget = self.tab_widget.currentWidget()
        if isinstance(widget, TwinEngine):
            return widget
        return None

    def add_new_tab(self, url=None, is_private=False):
        engine = TwinEngine(main_window=self, is_private=is_private)
        engine.set_interceptor(self.adblock_interceptor)
        return self.add_tab_from_engine(engine, url=url, is_private=is_private)

    def add_tab_from_engine(self, engine, url=None, is_private=False):
        engine.traffic_signal.connect(self.log_traffic)
        
        tab_title = "Private tab" if is_private else "New tab"
        index = self.tab_widget.addTab(engine, tab_title)
        self.tab_widget.setTabIcon(index, icon("private" if is_private else "orbit", self.theme_config["accent"]))
        self.tab_widget.setCurrentIndex(index)
        engine.setFocus()

        # Update tab title dynamically when page title changes
        engine.titleChanged.connect(lambda title, e=engine, p=is_private: self.update_tab_title(e, title, p))

        if url:
            engine.load_new_url(url)

        return engine

    def update_tab_title(self, engine, title, is_private=False):
        idx = self.tab_widget.indexOf(engine)
        if idx != -1:
            prefix = "Private · " if is_private else ""
            clean_title = title or "New tab"
            if title in ("about:blank", "Twin-Browser Startpage", "homepage.html"):
                clean_title = "New tab"
            self.tab_widget.setTabToolTip(idx, prefix + clean_title)
            if len(clean_title) > 22:
                clean_title = clean_title[:20] + "..."
            self.tab_widget.setTabText(idx, f"{prefix}{clean_title}")

    def close_tab(self, index):
        if index < 0:
            return
        if self.tab_widget.count() == 1 and not self.current_engine():
            self.add_new_tab()
        if self.tab_widget.count() > 1:
            widget = self.tab_widget.widget(index)
            self.tab_widget.removeTab(index)
            widget.deleteLater()
        else:
            engine = self.current_engine()
            if engine:
                engine.load_home()

    def close_current_tab(self):
        self.close_tab(self.tab_widget.currentIndex())

    def reload_current_tab(self):
        engine = self.current_engine()
        if engine:
            engine.reload()

    def toggle_proxy(self):
        is_on = self.proxy_manager.toggle_proxy()
        self.sidebar.proxy_btn.setText("Proxy · On" if is_on else "Proxy · Off")
        status_msg = f"Application Proxy Enabled -> {self.proxy_manager.host}:{self.proxy_manager.port}" if is_on else "Application Proxy Disabled."
        QMessageBox.information(self, "Proxy Switcher", status_msg)

    def open_cookie_manager(self):
        self.cookie_view = CookieManagerWidget(main_window=self)
        self.cookie_view.load_cookies()
        self.cookie_view.show()

    def open_encoder_decoder(self):
        self.encoder_view = EncoderDecoderWidget()
        self.encoder_view.show()

    def open_request_repeater(self):
        self.repeater_view = RequestRepeaterWidget(main_window=self)
        current_url = self.nav_bar.address_bar.text().strip()
        self.repeater_view.set_target_url(current_url)
        self.repeater_view.show()

    def open_tech_detector(self):
        self.tech_view = TechDetectorWidget(main_window=self)
        current_url = self.nav_bar.address_bar.text().strip()
        self.tech_view.set_target_url(current_url)
        self.tech_view.show()

    def open_vuln_fuzzer(self):
        self.fuzzer_view = VulnFuzzerWidget(main_window=self)
        current_url = self.nav_bar.address_bar.text().strip()
        self.fuzzer_view.set_target_url(current_url)
        self.fuzzer_view.show()

    def open_ai_hub(self):
        self.ai_hub_view = AIHubWidget(main_window=self)
        self.ai_hub_view.show()

    def open_shortcut_manager(self):
        self.shortcut_manager_widget.populate_table()
        self.shortcut_manager_widget.show()

    def toggle_adblocker(self):
        new_state = not self.adblock_interceptor.enabled
        self.adblock_interceptor.set_enabled(new_state)
        text = "Ad blocker · On" if new_state else "Ad blocker · Off"
        self.sidebar.adblock_btn.setText(text)
        status_msg = "Ad-Blocker Enabled!" if new_state else "Ad-Blocker Disabled!"
        QMessageBox.information(self, "Ad-Blocker", status_msg)

    def open_split_screen(self):
        split_widget = SplitScreenWidget(main_window=self)
        index = self.tab_widget.addTab(split_widget, "Split view")
        self.tab_widget.setTabIcon(index, icon("split"))
        self.tab_widget.setCurrentIndex(index)

    def open_script_injector(self):
        self.injector_view = ScriptInjectorWidget(main_window=self)
        self.injector_view.show()

    def open_download_manager(self):
        self.download_manager.load_history()
        self.download_manager.show()

    def on_tab_changed(self, index):
        engine = self.current_engine()
        self.nav_bar.set_engine(engine)

    def start_video_download(self):
        engine = self.current_engine()
        url = self.nav_bar.address_bar.text() if engine else ""
        quality = self.sidebar.quality_selector.currentText()

        if url:
            self.p_bar.setVisible(True)
            self.speed_label.setVisible(True)
            self.p_bar.setValue(0)
            
            self.download_worker = DownloadThread(url, quality)
            self.download_worker.progress_signal.connect(self.p_bar.setValue)
            self.download_worker.speed_signal.connect(self.speed_label.setText)
            self.download_worker.finished_signal.connect(lambda msg: self.on_download_finished(msg, url))
            self.download_worker.start()

    def on_download_finished(self, message, url):
        self.p_bar.setVisible(False)
        self.speed_label.setVisible(False)
        if "Finished" in message:
            download_dir = get_data_path("downloads")
            file_path = os.path.join(download_dir, "video.mp4")
            self.download_manager.add_record("Video Download", url, file_path, status="Completed")
        QMessageBox.information(self, "Twin-Browser", message)

    def go_home(self):
        engine = self.current_engine()
        if engine:
            self.nav_bar.address_bar.setText("twin://startpage")
            engine.load_home()
        else:
            self.add_new_tab()

    def log_traffic(self, method, status, url):
        engine = self.current_engine()
        if engine and engine.is_private:
            return  # Do not log traffic for private tabs
        self.monitor.add_log(method, status, url)

    def open_editor(self):
        self.editor = PayloadNotebook()
        self.editor.show()

    def show_bookmarks(self):
        self.bookmark_view = BookmarkManager(self)
        self.bookmark_view.show()

    def add_bookmark(self):
        engine = self.current_engine()
        url = self.nav_bar.address_bar.text() if engine else ""
        if url and url != "twin://startpage" and not url.startswith("twin://"):
            with open(get_data_path("bookmarks.txt"), "a") as f:
                f.write(url + "\n")
            QMessageBox.information(self, "Success", "Page Bookmarked!")

    def start_snake_game(self):
        self.game_window = SnakeGame()
        self.game_window.show()

    def run_site_scan(self):
        current_url = self.nav_bar.address_bar.text()
        if current_url and current_url != "twin://startpage" and not current_url.startswith("twin://"):
            scan_report = self.scanner.scan(current_url)
            QMessageBox.information(self, "Site Scan Results", scan_report)
        else:
            QMessageBox.warning(self, "Input Error", "Please enter a valid target URL first!")

    def open_theme_dialog(self):
        self.theme_dialog = ThemeDialog()
        self.theme_dialog.theme_updated_signal.connect(self.apply_theme)
        self.theme_dialog.show()

    def apply_theme(self, config_data):
        self.theme_config = config_data
        QApplication.instance().setStyleSheet(ThemeManager.generate_qss(config_data))
        self.sidebar.set_accent(config_data["accent"])
        for index in range(self.tab_widget.count()):
            page = self.tab_widget.widget(index)
            if isinstance(page, TwinEngine):
                glyph = "private" if page.is_private else "orbit"
                self.tab_widget.setTabIcon(index, icon(glyph, config_data["accent"]))
        for engine in self.findChildren(TwinEngine):
            engine.apply_home_theme()

    def run_subdomain_finder(self):
        current_url = self.nav_bar.address_bar.text().strip()
        if current_url and current_url != "twin://startpage" and not current_url.startswith("twin://"):
            self.subdomain_view = SubdomainDialog(current_url)
            self.subdomain_view.show()
        else:
            QMessageBox.warning(self, "Input Error", "Please enter or navigate to a target website first!")

    def secure_navigate(self):
        url = self.nav_bar.address_bar.text().strip()
        engine = self.current_engine()
        if not engine:
            return

        if not url or url == "twin://startpage" or "homepage.html" in url:
            self.nav_bar.address_bar.setText("twin://startpage")
            engine.load_home()
            return

        if not (url.startswith('http://') or url.startswith('https://')):
            if " " in url or ("." not in url and ":" not in url and url != "localhost"):
                url = "https://www.google.com/search?q=" + quote_plus(url)
            else:
                url = "https://" + url

        is_safe, reason = self.security.is_url_safe(url)
        
        if is_safe:
            engine.load_new_url(url)
        else:
            QMessageBox.warning(self, "Security Risk", f"Access Blocked: {reason}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TwinBrowser()
    window.show()
    sys.exit(app.exec())
