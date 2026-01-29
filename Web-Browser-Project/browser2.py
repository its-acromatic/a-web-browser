import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QTabWidget, QLineEdit, QToolBar
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QIcon
import requests


class Browser(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Acro-Man-Browse")
        self.setGeometry(100, 100, 1200, 800)

        # Tabs System
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.setCentralWidget(self.tabs)

        # First Tab
        self.add_new_tab(QUrl("https://www.google.com"), "Google")

        # Toolbar
        self.navbar = QToolBar()
        self.addToolBar(self.navbar)

        # Buttons
        back_btn = QPushButton("←")
        back_btn.clicked.connect(lambda: self.tabs.currentWidget().back())
        self.navbar.addWidget(back_btn)

        forward_btn = QPushButton("→")
        forward_btn.clicked.connect(lambda: self.tabs.currentWidget().forward())
        self.navbar.addWidget(forward_btn)

        reload_btn = QPushButton("⟳")
        reload_btn.clicked.connect(lambda: self.tabs.currentWidget().reload())
        self.navbar.addWidget(reload_btn)

        # URL Bar
        self.url_bar = QLineEdit()
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        self.navbar.addWidget(self.url_bar)

        # New Tab Button
        new_tab_btn = QPushButton("+")
        new_tab_btn.clicked.connect(self.add_new_blank_tab)
        self.navbar.addWidget(new_tab_btn)

        # Update URL when changing tabs
        self.tabs.currentChanged.connect(self.update_url_bar)

    def add_new_tab(self, qurl=None, label="New Tab"):
        if qurl is None:
            qurl = QUrl("https://www.google.com")

        browser = QWebEngineView()
        browser.setUrl(qurl)

        index = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(index)

        browser.urlChanged.connect(lambda url, browser=browser: self.update_url_bar_on_change(browser, url))
        browser.titleChanged.connect(lambda title, browser=browser: self.update_tab_title(browser, title))
        browser.iconChanged.connect(lambda icon, browser=browser: self.update_tab_favicon(browser, icon))

    def add_new_blank_tab(self):
        self.add_new_tab(QUrl("https://www.google.com"), "New Tab")

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)

    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.tabs.currentWidget().setUrl(QUrl(url))

    def update_url_bar(self, index):
        current_browser = self.tabs.widget(index)
        if current_browser:
            self.url_bar.setText(current_browser.url().toString())

    def update_url_bar_on_change(self, browser, url):
        if self.tabs.currentWidget() == browser:
            self.url_bar.setText(url.toString())

    def update_tab_title(self, browser, title):
        index = self.tabs.indexOf(browser)
        self.tabs.setTabText(index, title)
        self.update_favicon(browser)

    def update_tab_favicon(self, browser, icon):
        index = self.tabs.indexOf(browser)
        if not icon.isNull():
            self.tabs.setTabIcon(index, icon)
        else:
            self.update_favicon(browser)  # Try to fetch favicon manually if not provided

    def update_favicon(self, browser):
        """ Fetch favicon manually if the website does not provide one. """
        index = self.tabs.indexOf(browser)
        url = browser.url().toString()
        domain = url.split("/")[2] if "://" in url else url

        favicon_url = f"https://www.google.com/s2/favicons?sz=32&domain={domain}"
        
        try:
            response = requests.get(favicon_url, stream=True)
            if response.status_code == 200:
                icon = QIcon()
                icon.addPixmap(QIcon(favicon_url).pixmap(16, 16))
                self.tabs.setTabIcon(index, icon)
        except:
            pass  # Ignore errors if favicon fetch fails


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Browser()
    window.show()
    sys.exit(app.exec())
