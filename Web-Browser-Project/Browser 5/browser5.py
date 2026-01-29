import sys, os, json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QPushButton, QWidget,
    QTabWidget, QLineEdit, QToolBar, QListWidget, QListWidgetItem,
    QHBoxLayout, QLabel, QMenu, QDialog, QTextEdit
)
from PyQt6.QtGui import QIcon, QAction, QPalette, QColor
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWebEngineWidgets import QWebEngineView

HISTORY_FILE = "history.json"
BOOKMARKS_FILE = "bookmarks.json"
SETTINGS_FILE = "settings.json"

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Browser 5")
        self.setWindowIcon(QIcon("favicon.png"))
        self.resize(1200, 800)
        self.incognito = False

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_urlbar)
        self.setCentralWidget(self.tabs)

        self.create_navbar()
        self.load_settings()
        self.add_new_tab(QUrl(self.homepage), "New Tab")

    def create_navbar(self):
        navtb = QToolBar()
        self.addToolBar(navtb)

        for icon, func in [("⮜", lambda: self.tabs.currentWidget().back()),
                           ("⮞", lambda: self.tabs.currentWidget().forward()),
                           ("⭮", lambda: self.tabs.currentWidget().reload()),
                           ("🏠", self.navigate_home)]:
            btn = QPushButton(icon)
            btn.clicked.connect(func)
            navtb.addWidget(btn)

        self.urlbar = QLineEdit()
        self.urlbar.returnPressed.connect(self.navigate_to_url)
        navtb.addWidget(self.urlbar)

        for label, func in [("+", self.add_new_tab),
                            ("🔖", self.open_bookmarks),
                            ("🕘", self.open_history),
                            ("🌙", self.toggle_dark_mode),
                            ("🕵️", self.toggle_incognito),
                            ("⚙️", self.open_settings)]:
            btn = QPushButton(label)
            btn.clicked.connect(func)
            navtb.addWidget(btn)

    def add_new_tab(self, qurl=None, label="New Tab"):
        if qurl is None:
            qurl = QUrl(self.homepage)
        browser = QWebEngineView()
        browser.setUrl(qurl)
        i = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(i)
        browser.urlChanged.connect(lambda qurl, b=browser: self.update_urlbar(qurl, b))
        browser.loadFinished.connect(lambda _, b=browser: self.tabs.setTabText(self.tabs.indexOf(b), b.page().title()))
        browser.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        browser.customContextMenuRequested.connect(self.custom_context_menu)

    def close_tab(self, i):
        if self.tabs.count() > 1:
            self.tabs.removeTab(i)

    def update_urlbar(self, qurl=None, browser=None):
        if browser != self.tabs.currentWidget():
            return
        self.urlbar.setText(qurl.toString())
        self.urlbar.setCursorPosition(0)
        if not self.incognito:
            self.add_to_history(qurl.toString(), browser.page().title())

    def navigate_home(self):
        self.tabs.currentWidget().setUrl(QUrl(self.homepage))

    def navigate_to_url(self):
        q = QUrl(self.urlbar.text())
        if q.scheme() == "":
            q.setScheme("https")
        self.tabs.currentWidget().setUrl(q)

    def toggle_incognito(self):
        self.incognito = not self.incognito
        self.setWindowTitle("Browser 5 - Incognito" if self.incognito else "Browser 5")

    def toggle_dark_mode(self):
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.ColorRole.Window, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
        dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
        dark_palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
        dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(142, 45, 197).lighter())
        dark_palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
        QApplication.instance().setPalette(dark_palette)

    def add_to_history(self, url, title):
        entry = {"title": title, "url": url}
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except:
            history = []
        if entry not in history:
            history.append(entry)
        with open(HISTORY_FILE, "w") as f:
            json.dump(history[-100:], f, indent=2)

    def open_history(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("History")
        dlg.resize(500, 500)
        layout = QVBoxLayout()

        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
            for entry in reversed(history):
                h_layout = QHBoxLayout()
                title = entry["title"] or "(No title)"
                url = entry["url"]
                label = QLabel(f"{title}")
                label.setToolTip(url)
                if len(url) > 40:
                    label.setText(f"{title}\n{url[:40]}...")
                else:
                    label.setText(f"{title}\n{url}")
                btn_open = QPushButton("Open")
                btn_open.clicked.connect(lambda _, u=url: self.add_new_tab(QUrl(u), title))
                btn_del = QPushButton("❌")
                btn_del.clicked.connect(lambda _, u=url: self.delete_history(u, dlg))
                h_layout.addWidget(label)
                h_layout.addWidget(btn_open)
                h_layout.addWidget(btn_del)
                layout.addLayout(h_layout)
        except:
            layout.addWidget(QLabel("No history found."))

        dlg.setLayout(layout)
        dlg.exec()

    def delete_history(self, url, dlg):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
            history = [h for h in history if h["url"] != url]
            with open(HISTORY_FILE, "w") as f:
                json.dump(history, f, indent=2)
            dlg.close()
            self.open_history()
        except:
            pass

    def open_bookmarks(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Bookmarks")
        dlg.resize(500, 500)
        layout = QVBoxLayout()

        try:
            with open(BOOKMARKS_FILE, "r") as f:
                bookmarks = json.load(f)
            for entry in bookmarks:
                title = entry["title"]
                url = entry["url"]
                h_layout = QHBoxLayout()
                label = QLabel(f"{title}\n{url}")
                label.setToolTip(url)
                btn_open = QPushButton("Open")
                btn_open.clicked.connect(lambda _, u=url: self.add_new_tab(QUrl(u), title))
                btn_del = QPushButton("❌")
                btn_del.clicked.connect(lambda _, u=url: self.delete_bookmark(u, dlg))
                h_layout.addWidget(label)
                h_layout.addWidget(btn_open)
                h_layout.addWidget(btn_del)
                layout.addLayout(h_layout)
        except:
            layout.addWidget(QLabel("No bookmarks yet."))

        dlg.setLayout(layout)
        dlg.exec()

    def delete_bookmark(self, url, dlg):
        try:
            with open(BOOKMARKS_FILE, "r") as f:
                bookmarks = json.load(f)
            bookmarks = [b for b in bookmarks if b["url"] != url]
            with open(BOOKMARKS_FILE, "w") as f:
                json.dump(bookmarks, f, indent=2)
            dlg.close()
            self.open_bookmarks()
        except:
            pass

    def custom_context_menu(self, point):
        menu = QMenu()
        menu.addAction("Back", lambda: self.tabs.currentWidget().back())
        menu.addAction("Forward", lambda: self.tabs.currentWidget().forward())
        menu.addAction("Reload", lambda: self.tabs.currentWidget().reload())
        menu.addAction("View Page Source", self.view_source)
        menu.exec(self.tabs.currentWidget().mapToGlobal(point))

    def view_source(self):
        self.tabs.currentWidget().page().toHtml(self.show_source)

    def show_source(self, html):
        dlg = QDialog(self)
        dlg.setWindowTitle("Page Source")
        layout = QVBoxLayout()
        text = QTextEdit()
        text.setText(html)
        layout.addWidget(text)
        dlg.setLayout(layout)
        dlg.resize(800, 600)
        dlg.exec()

    def load_settings(self):
        try:
            with open(SETTINGS_FILE, "r") as f:
                settings = json.load(f)
            self.homepage = settings.get("homepage", "https://www.google.com")
        except:
            self.homepage = "https://www.google.com"

    def open_settings(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Settings")
        layout = QVBoxLayout()
        homepage_edit = QLineEdit(self.homepage)
        layout.addWidget(QLabel("Homepage URL:"))
        layout.addWidget(homepage_edit)

        btn_save = QPushButton("Save")
        btn_save.clicked.connect(lambda: self.save_settings(homepage_edit.text(), dlg))
        layout.addWidget(btn_save)

        dlg.setLayout(layout)
        dlg.exec()

    def save_settings(self, homepage, dlg):
        with open(SETTINGS_FILE, "w") as f:
            json.dump({"homepage": homepage}, f)
        self.homepage = homepage
        dlg.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    browser = Browser()
    browser.show()
    sys.exit(app.exec())
