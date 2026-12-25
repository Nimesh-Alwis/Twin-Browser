import json
import os
from PyQt6.QtGui import QColor
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile
from PyQt6.QtCore import QUrl, pyqtSignal

from path_utils import get_resource_path

class TwinEngine(QWebEngineView):
    traffic_signal = pyqtSignal(str, str, str) 

    def __init__(self, main_window=None, is_private=False):
        super().__init__()
        self.main_window = main_window
        self.is_private = is_private

        if self.is_private:
            # Off-the-record profile for Incognito Mode (no cache, history, or cookies saved to disk)
            self.private_profile = QWebEngineProfile(parent=self)
            self.private_page = QWebEnginePage(self.private_profile, self)
            self.setPage(self.private_page)

        self.default_ua = self.page().profile().httpUserAgent()
        self.home_file_path = get_resource_path("homepage.html")
        self.load_home()
        
        self.urlChanged.connect(self.on_url_changed)
        self.loadFinished.connect(self.on_load_finished)

    def set_interceptor(self, interceptor):
        if interceptor:
            self.page().profile().setUrlRequestInterceptor(interceptor)

    def createWindow(self, _type):
        new_engine = TwinEngine(main_window=self.main_window, is_private=self.is_private)
        if self.main_window:
            self.main_window.add_tab_from_engine(new_engine, is_private=self.is_private)
        return new_engine

    def load_home(self):
        if os.path.exists(self.home_file_path):
            self.setUrl(QUrl.fromLocalFile(self.home_file_path))
        else:
            self.setUrl(QUrl("https://www.google.com"))

    def set_custom_user_agent(self, user_agent):
        if user_agent:
            self.page().profile().setHttpUserAgent(user_agent)
        else:
            self.page().profile().setHttpUserAgent(self.default_ua)
        self.reload()

    def load_new_url(self, url_text):
        if url_text.startswith("file://") or "homepage.html" in url_text or url_text == "twin://startpage":
            self.load_home()
            return

        if not (url_text.startswith('http://') or url_text.startswith('https://')):
            url_text = 'https://' + url_text
        self.setUrl(QUrl(url_text))

    def on_url_changed(self, url):
        home = url == QUrl.fromLocalFile(self.home_file_path)
        color = self.main_window.theme_config["bg"] if home and self.main_window else "white"
        self.page().setBackgroundColor(QColor(color))
        self.traffic_signal.emit("GET", "Pending...", url.toString())

    def on_load_finished(self, success):
        if success:
            self.apply_home_theme()
        status = "200 OK" if success else "Failed/Blocked"
        current_url = self.url().toString()
        self.traffic_signal.emit("GET", status, current_url)

    def apply_home_theme(self):
        if not self.main_window or self.url() != QUrl.fromLocalFile(self.home_file_path):
            return
        theme = self.main_window.theme_config.copy()
        wallpaper = theme.get("wallpaper", "orbit")
        if os.path.isabs(wallpaper):
            theme["wallpaper"] = QUrl.fromLocalFile(wallpaper).toString()
        elif wallpaper == "purple_sunset_wallpaper.png":
            theme["wallpaper"] = "sunset"
        self.page().runJavaScript(f"window.applyTheme?.({json.dumps(theme)})")
