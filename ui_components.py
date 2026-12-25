from PyQt6.QtCore import Qt, QSize, QVariantAnimation, QEasingCurve, QUrl
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QComboBox, QLabel, QScrollArea,
    QLineEdit, QPushButton, QTabBar, QStackedWidget, QMenu, QWidgetAction,
)

from orbit_icons import icon, action_button


def icon_button(name, label):
    button = action_button("", name)
    button.setToolTip(label)
    button.setAccessibleName(label)
    button.setObjectName("iconButton")
    button.setFixedSize(32, 32)
    button.setIconSize(QSize(18, 18))
    return button


class BrowserTabs(QTabBar):
    """Keep the page with its tab even when the strip is reordered."""
    def __init__(self):
        super().__init__()
        self.pages = QStackedWidget()
        self.setDrawBase(False)
        self.setMovable(True)
        self.setExpanding(False)
        self.setUsesScrollButtons(True)
        self.setElideMode(Qt.TextElideMode.ElideRight)
        self.setIconSize(QSize(16, 16))
        self.setFixedHeight(43)
        self.currentChanged.connect(self.show_page)

    def addTab(self, page, title):
        self.pages.addWidget(page)
        index = super().addTab(title)
        self.setTabData(index, page)
        close = icon_button("close", "Close tab")
        close.setObjectName("closeTab")
        close.setFixedSize(20, 20)
        close.setIconSize(QSize(14, 14))
        close.clicked.connect(lambda: self.tabCloseRequested.emit(self.indexOf(page)))
        self.setTabButton(index, self.ButtonPosition.RightSide, close)
        return index

    def show_page(self, index):
        page = self.tabData(index)
        if page is not None:
            self.pages.setCurrentWidget(page)

    def currentWidget(self):
        return self.tabData(self.currentIndex())

    def widget(self, index):
        return self.tabData(index)

    def indexOf(self, page):
        return next((i for i in range(self.count()) if self.tabData(i) == page), -1)

    def removeTab(self, index):
        page = self.tabData(index)
        super().removeTab(index)
        self.pages.removeWidget(page)


class NavigationBar(QWidget):
    def __init__(self, browser_engine):
        super().__init__()
        self.setObjectName("navigation")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.engine = None
        self.sidebar_toggle_btn = icon_button("panel", "Expand or collapse sidebar")
        self.back_btn = icon_button("back", "Back")
        self.forward_btn = icon_button("forward", "Forward")
        self.reload_btn = icon_button("reload", "Reload")
        self.home_btn = icon_button("home", "Home")
        self.address_bar = QLineEdit()
        self.address_bar.setObjectName("address")
        self.address_bar.setPlaceholderText("Search or enter an address")
        self.address_bar.setAccessibleName("Address bar")
        self.address_bar.addAction(icon("search"), QLineEdit.ActionPosition.LeadingPosition)
        self.bookmark_action = self.address_bar.addAction(
            icon("star"), QLineEdit.ActionPosition.TrailingPosition)
        self.bookmark_action.setToolTip("Bookmark page")
        self.split_btn = icon_button("split", "Split view")
        self.options = icon_button("screen", "Browser identity")
        self.ua_combo = QComboBox()
        self.ua_combo.addItems(["Default (Twin-Browser)", "Google Chrome (Windows)",
                               "Googlebot", "iPhone Safari", "cURL"])
        self.ua_combo.currentTextChanged.connect(self.change_user_agent)
        menu = QMenu(self.options)
        menu.addSection("Browser identity")
        picker = QWidgetAction(menu)
        picker.setDefaultWidget(self.ua_combo)
        menu.addAction(picker)
        self.options.setMenu(menu)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 7, 12, 9)
        layout.setSpacing(3)
        for button in (self.sidebar_toggle_btn, self.back_btn, self.forward_btn,
                       self.reload_btn, self.home_btn):
            layout.addWidget(button)
        layout.addSpacing(7)
        layout.addWidget(self.address_bar, 1)
        layout.addSpacing(7)
        layout.addWidget(self.split_btn)
        layout.addWidget(self.options)
        self.set_engine(browser_engine)

    def set_engine(self, engine):
        buttons = (self.back_btn, self.forward_btn, self.reload_btn)
        if self.engine:
            for button in buttons:
                button.clicked.disconnect()
            self.engine.urlChanged.disconnect(self.update_address_bar)
        self.engine = engine
        for widget in (*buttons, self.home_btn, self.options, self.address_bar):
            widget.setEnabled(engine is not None)
        if engine is None:
            self.address_bar.setText("Split view")
            return
        for button, action in zip(buttons, (engine.back, engine.forward, engine.reload)):
            button.clicked.connect(action)
        engine.urlChanged.connect(self.update_address_bar)
        self.update_address_bar(engine.url())

    def update_address_bar(self, url):
        home = QUrl.fromLocalFile(self.engine.home_file_path)
        self.address_bar.setText("twin://startpage" if url == home or url.isEmpty() else url.toString())

    def change_user_agent(self, text):
        user_agents = {
            "Default (Twin-Browser)": "",
            "Google Chrome (Windows)": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
            "iPhone Safari": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
            "cURL": "curl/7.68.0"
        }
        selected_ua = user_agents.get(text, "")
        if self.engine:
            self.engine.set_custom_user_agent(selected_ua)


class ToolsSidebar(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.expanded = False
        self.setFixedWidth(54)
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(185)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self.setFixedWidth)
        self.animation.finished.connect(self.finish_toggle)
        rail = QVBoxLayout(self)
        rail.setContentsMargins(7, 6, 7, 10)
        rail.setSpacing(5)
        self.quick = []
        for attr, glyph, label in (
            ("brand", "twin", "Twin Browser"),
            ("home_btn", "home", "Home"),
            ("split_view_btn", "split", "Split view"),
            ("view_bookmarks_btn", "bookmark", "Bookmarks"),
            ("download_manager_btn", "download", "Downloads"),
            ("ai_hub_btn", "spark", "AI Hub"),
            ("more", "grid", "All tools"),
        ):
            self.add_quick(rail, attr, glyph, label)
        self.brand.clicked.connect(self.toggle_sidebar)
        self.more.clicked.connect(self.toggle_sidebar)
        self.brand.setIconSize(QSize(26, 26))
        self.brand.setToolTip("Expand or collapse sidebar")
        self.more.setCheckable(True)

        self.tools = QScrollArea()
        self.tools.setWidgetResizable(True)
        self.tools.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tools.hide()
        content = QWidget()
        content.setObjectName("tools")
        panel = QVBoxLayout(content)
        panel.setContentsMargins(0, 0, 6, 0)
        panel.setSpacing(3)
        for title, actions in (
            ("Browsing", [
                ("incognito_btn", "Private tab"), ("bookmark_btn", "Bookmark page"),
                ("adblock_btn", "Ad blocker · On"), ("shortcuts_btn", "Keyboard shortcuts"),
                ("game_btn", "Snake")]),
            ("Tools", [
                ("proxy_btn", "Proxy · Off"), ("repeater_btn", "Request repeater"),
                ("cookie_manager_btn", "Cookies"), ("encoder_btn", "Encoder / Decoder"),
                ("tech_detector_btn", "Technology detector"), ("vuln_fuzzer_btn", "Parameter fuzzer"),
                ("script_injector_btn", "Script injector"), ("scan_btn", "Site scanner"),
                ("subdomain_btn", "Subdomains"), ("traffic_btn", "Traffic monitor"),
                ("notes_btn", "Notes")]),
            ("Media", [("download_btn", "Download video")]),
        ):
            heading = QLabel(title.upper())
            heading.setObjectName("section")
            panel.addWidget(heading)
            if title == "Media":
                self.quality_selector = QComboBox()
                self.quality_selector.addItems(["Best", "1080p", "720p", "480p", "360p"])
                panel.addWidget(self.quality_selector)
            for attr, label in actions:
                button = QPushButton(label)
                button.setCursor(Qt.CursorShape.PointingHandCursor)
                setattr(self, attr, button)
                panel.addWidget(button)
        panel.addStretch()
        self.tools.setWidget(content)
        rail.addWidget(self.tools, 1)
        self.gap = QWidget()
        self.gap.setObjectName("railGap")
        rail.addWidget(self.gap, 1)
        self.add_quick(rail, "theme_btn", "settings", "Appearance")
        self.set_accent("#62e6e0")

    def add_quick(self, layout, attr, glyph, label):
        button = icon_button(glyph, label)
        button.setFixedSize(40, 38)
        button.setObjectName("railButton")
        button.setIconSize(QSize(19, 19))
        setattr(self, attr, button)
        layout.addWidget(button)
        self.quick.append(button)

    def set_accent(self, color):
        self.brand.setIcon(icon("twin", color))
        self.home_btn.setIcon(icon("home", color))

    def toggle_sidebar(self):
        self.animation.stop()
        self.expanded = not self.expanded
        self.more.setChecked(self.expanded)
        self.tools.hide()
        self.gap.show()
        for button in self.quick:
            button.setText("")
            button.setFixedWidth(40)
        self.animation.setStartValue(self.width())
        self.animation.setEndValue(236 if self.expanded else 54)
        self.animation.start()

    def finish_toggle(self):
        if self.expanded:
            for button in self.quick:
                button.setFixedWidth(220)
                button.setText("  " + button.accessibleName())
            self.gap.hide()
            self.tools.show()
