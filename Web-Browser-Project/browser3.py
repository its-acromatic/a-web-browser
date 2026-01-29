import sys
import json
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QPushButton, QWidget,
    QTabWidget, QLineEdit, QToolBar, QMessageBox, QListWidget, 
    QHBoxLayout, QLabel, QListWidgetItem
)
from PyQt6.QtWebEngineWidgets import QWebEngineView

HISTORY_FILE = "history.json"

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Cruiser")
        self.setGeometry(100, 100, 1200, 800)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_window_title)

        self.setCentralWidget(self.tabs)

        self.toolbar = QToolBar()
        self.addToolBar(self.toolbar)

        self.back_button = QPushButton("◀")
        self.back_button.clicked.connect(self.go_back)
        self.toolbar.addWidget(self.back_button)

        self.forward_button = QPushButton("▶")
        self.forward_button.clicked.connect(self.go_forward)
        self.toolbar.addWidget(self.forward_button)

        self.refresh_button = QPushButton("⟳")
        self.refresh_button.clicked.connect(self.refresh_page)
        self.toolbar.addWidget(self.refresh_button)

        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.toolbar.addWidget(self.url_bar)

        self.history_button = QPushButton("📜 History")
        self.history_button.clicked.connect(self.open_history)
        self.toolbar.addWidget(self.history_button)

        self.new_tab_button = QPushButton("+ New Tab")
        self.new_tab_button.clicked.connect(lambda: self.add_new_tab(QUrl("https://www.google.com")))
        self.toolbar.addWidget(self.new_tab_button)

        self.add_new_tab(QUrl("https://www.google.com"))

    def add_new_tab(self, url=QUrl("https://www.google.com")):
        browser = QWebEngineView()
        browser.setUrl(url)
        browser.urlChanged.connect(lambda qurl, browser=browser: self.update_url(qurl, browser))
        browser.loadFinished.connect(lambda _, browser=browser: self.update_title(browser))
        browser.iconChanged.connect(lambda icon, browser=browser: self.update_favicon(icon, browser))

        index = self.tabs.addTab(browser, "Loading...")
        self.tabs.setCurrentIndex(index)

    def update_title(self, browser):
        title = browser.page().title()
        index = self.tabs.indexOf(browser)
        if index != -1:
            self.tabs.setTabText(index, title)

    def update_favicon(self, icon, browser):
        index = self.tabs.indexOf(browser)
        if index != -1:
            self.tabs.setTabIcon(index, icon)

    def update_window_title(self, index):
        if index != -1:
            current_browser = self.tabs.widget(index)
            if isinstance(current_browser, QWebEngineView):
                self.setWindowTitle(current_browser.page().title())

    def update_url(self, qurl, browser):
        self.url_bar.setText(qurl.toString())
        index = self.tabs.indexOf(browser)
        if index != -1:
            self.tabs.setTabText(index, "Loading...")  

        self.save_to_history(qurl.toString())

    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.tabs.currentWidget().setUrl(QUrl(url))

    def go_back(self):
        if self.tabs.count() > 0:
            self.tabs.currentWidget().back()

    def go_forward(self):
        if self.tabs.count() > 0:
            self.tabs.currentWidget().forward()

    def refresh_page(self):
        if self.tabs.count() > 0:
            self.tabs.currentWidget().reload()

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)
        else:
            self.close()

    def save_to_history(self, url):
        try:
            with open(HISTORY_FILE, "r") as file:
                history = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            history = []

        if url not in history:
            history.append(url)

        with open(HISTORY_FILE, "w") as file:
            json.dump(history, file, indent=4)

    def open_history(self):
        self.history_window = HistoryWindow(self)
        self.history_window.show()


class HistoryWindow(QWidget):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.setWindowTitle("History")
        self.setGeometry(200, 200, 500, 600)

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.history_list = QListWidget()
        self.layout.addWidget(self.history_list)

        self.load_history()

        self.clear_button = QPushButton("Clear All History")
        self.clear_button.clicked.connect(self.clear_all_history)
        self.layout.addWidget(self.clear_button)

    def load_history(self):
        try:
            with open(HISTORY_FILE, "r") as file:
                history = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            history = []

        self.history_list.clear()

        if not history:
            self.history_list.addItem("No History Available")
            return

        for url in history:
            self.add_history_item(url)

    def add_history_item(self, url):
        item_widget = QWidget()
        hbox = QHBoxLayout()

        url_label = QLabel(url)
        url_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        open_button = QPushButton("Open")
        delete_button = QPushButton("❌")

        open_button.setFixedWidth(50)
        delete_button.setFixedWidth(30)

        open_button.clicked.connect(lambda _, url=url: self.open_history_url(url))
        delete_button.clicked.connect(lambda _, url=url: self.remove_history_item(url))

        hbox.addWidget(url_label)
        hbox.addWidget(open_button)
        hbox.addWidget(delete_button)
        hbox.setAlignment(Qt.AlignmentFlag.AlignLeft)

        item_widget.setLayout(hbox)

        list_item = QListWidgetItem()
        list_item.setSizeHint(item_widget.sizeHint())

        self.history_list.addItem(list_item)
        self.history_list.setItemWidget(list_item, item_widget)

    def open_history_url(self, url):
        self.browser.tabs.currentWidget().setUrl(QUrl(url))

    def remove_history_item(self, url):
        try:
            with open(HISTORY_FILE, "r") as file:
                history = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            history = []

        if url in history:
            history.remove(url)

        with open(HISTORY_FILE, "w") as file:
            json.dump(history, file, indent=4)

        self.load_history()

    def clear_all_history(self):
        with open(HISTORY_FILE, "w") as file:
            json.dump([], file)

        self.history_list.clear()
        self.history_list.addItem("No History Available")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    browser = Browser()
    browser.show()
    sys.exit(app.exec())
