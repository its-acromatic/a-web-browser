import sys, os, json
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QPushButton, QWidget,
    QTabWidget, QLineEdit, QToolBar, QListWidget, QHBoxLayout, QLabel,
    QMessageBox, QDialog, QListWidgetItem, QMenu, QTextEdit
)
from PyQt6.QtWebEngineWidgets import QWebEngineView

HISTORY_FILE = "history.json"

class MyWebEngineView(QWebEngineView):
    def __init__(self, parent=None):
        super().__init__(parent)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        back = menu.addAction("⬅ Back")
        forward = menu.addAction("➡ Forward")
        reload = menu.addAction("🔄 Reload")
        view_source = menu.addAction("🔍 View Page Source")
        menu.addSeparator()
        inspect = menu.addAction("🧪 Inspect (Disabled)")

        action = menu.exec(event.globalPos())

        if action == back:
            self.back()
        elif action == forward:
            self.forward()
        elif action == reload:
            self.reload()
        elif action == view_source:
            self.page().toHtml(self.show_source)

    def show_source(self, html):
        dlg = QDialog(self)
        dlg.setWindowTitle("Page Source")
        dlg.resize(800, 600)
        layout = QVBoxLayout()
        text = QTextEdit()
        text.setPlainText(html)
        text.setReadOnly(True)
        layout.addWidget(text)
        dlg.setLayout(layout)
        dlg.exec()

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Browser 4 Enhanced")
        self.setWindowIcon(QIcon("favicon.png"))
        self.incognito_mode = False

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_tab_title)
        self.setCentralWidget(self.tabs)

        self.toolbar = QToolBar()
        self.addToolBar(self.toolbar)

        self.back_button = QAction("◀", self)
        self.back_button.triggered.connect(self.go_back)
        self.toolbar.addAction(self.back_button)

        self.forward_button = QAction("▶", self)
        self.forward_button.triggered.connect(self.go_forward)
        self.toolbar.addAction(self.forward_button)

        self.refresh_button = QAction("🔄", self)
        self.refresh_button.triggered.connect(self.refresh_page)
        self.toolbar.addAction(self.refresh_button)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.toolbar.addWidget(self.url_bar)

        self.new_tab_button = QAction("➕", self)
        self.new_tab_button.triggered.connect(lambda: self.add_new_tab(QUrl("https://www.google.com")))
        self.toolbar.addAction(self.new_tab_button)

        self.history_button = QAction("📜", self)
        self.history_button.triggered.connect(self.show_history)
        self.toolbar.addAction(self.history_button)

        self.incognito_button = QAction("🕶 Incognito", self)
        self.incognito_button.triggered.connect(self.toggle_incognito)
        self.toolbar.addAction(self.incognito_button)

        self.incognito_label = QLabel("")
        self.toolbar.addWidget(self.incognito_label)

        self.load_history()
        self.add_new_tab(QUrl("https://www.google.com"))

    def add_new_tab(self, url):
        browser = MyWebEngineView()
        browser.setUrl(url)
        browser.urlChanged.connect(lambda qurl, b=browser: self.update_url(qurl, b))
        browser.titleChanged.connect(lambda title, b=browser: self.update_tab_title(b, title))
        browser.iconChanged.connect(lambda icon, b=browser: self.tabs.setTabIcon(self.tabs.indexOf(b), icon))

        i = self.tabs.addTab(browser, "New Tab")
        self.tabs.setCurrentIndex(i)

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)
        else:
            self.close()

    def update_url(self, qurl, browser):
        if self.tabs.currentWidget() == browser:
            self.url_bar.setText(qurl.toString())
        if not self.incognito_mode:
            title = self.tabs.tabText(self.tabs.currentIndex())
            self.add_to_history(qurl.toString(), title)

    def update_tab_title(self, browser=None, title=None):
        if browser and title:
            i = self.tabs.indexOf(browser)
            if i != -1:
                self.tabs.setTabText(i, title)

    def go_back(self):
        current = self.tabs.currentWidget()
        if current:
            current.back()

    def go_forward(self):
        current = self.tabs.currentWidget()
        if current:
            current.forward()

    def refresh_page(self):
        current = self.tabs.currentWidget()
        if current:
            current.reload()

    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.tabs.currentWidget().setUrl(QUrl(url))

    def toggle_incognito(self):
        self.incognito_mode = not self.incognito_mode
        if self.incognito_mode:
            self.incognito_label.setText("🕶 Incognito Mode")
            self.history = []
        else:
            self.incognito_label.setText("")
            self.load_history()

    def show_history(self):
        if self.incognito_mode:
            QMessageBox.information(self, "Incognito", "No history in incognito mode.")
            return
        self.history_win = HistoryWindow(self)
        self.history_win.show()

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r") as f:
                    data = json.load(f)
                    if isinstance(data, list) and all(isinstance(d, dict) for d in data):
                        self.history = data
                    else:
                        self.history = []
            except Exception:
                self.history = []
        else:
            self.history = []

    def save_history(self):
        with open(HISTORY_FILE, "w") as f:
            json.dump(self.history, f)

    def add_to_history(self, url, title):
        if any(h.get("url") == url for h in self.history):
            return
        self.history.append({"url": url, "title": title})
        self.save_history()

class HistoryWindow(QDialog):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.setWindowTitle("History")
        self.setGeometry(300, 200, 600, 500)

        layout = QVBoxLayout()
        self.list = QListWidget()
        layout.addWidget(self.list)

        self.clear_btn = QPushButton("🧹 Clear All")
        self.clear_btn.clicked.connect(self.clear_history)
        layout.addWidget(self.clear_btn)

        self.setLayout(layout)
        self.update_list()

    def update_list(self):
        self.list.clear()
        for h in self.browser.history:
            item = QListWidgetItem()
            w = QWidget()
            v = QVBoxLayout()
            v.setContentsMargins(5, 2, 5, 2)

            title = QLabel(h.get("title", "Untitled"))

            full_url = h.get("url", "")
            display_url = full_url if len(full_url) <= 20 else full_url[:20] + "..."
            url = QLabel(display_url)
            url.setStyleSheet("color: gray; font-size: 10px;")
            url.setToolTip(full_url)

            btns = QHBoxLayout()
            open_btn = QPushButton("Open")
            del_btn = QPushButton("❌")

            open_btn.clicked.connect(lambda _, u=full_url: self.open_url(u))
            del_btn.clicked.connect(lambda _, u=full_url: self.delete_url(u))

            btns.addWidget(open_btn)
            btns.addWidget(del_btn)

            v.addWidget(title)
            v.addWidget(url)
            v.addLayout(btns)
            w.setLayout(v)
            item.setSizeHint(w.sizeHint())

            self.list.addItem(item)
            self.list.setItemWidget(item, w)

    def open_url(self, url):
        self.browser.add_new_tab(QUrl(url))

    def delete_url(self, url):
        self.browser.history = [h for h in self.browser.history if h.get("url") != url]
        self.browser.save_history()
        self.update_list()

    def clear_history(self):
        self.browser.history = []
        self.browser.save_history()
        self.update_list()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = Browser()
    win.show()
    sys.exit(app.exec())
