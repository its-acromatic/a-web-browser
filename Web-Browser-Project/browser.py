import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QLineEdit
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl

class Browser(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Acro-Man-Browse")
        self.setGeometry(100, 100, 1200, 800)

        # Web view
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl("https://www.google.com"))

        # Compact Navbar (Minimal Space)
        self.url_bar = QLineEdit()
        self.url_bar.setFixedHeight(30)
        self.url_bar.returnPressed.connect(self.navigate_to_url)

        self.back_btn = QPushButton("⬅")
        self.back_btn.setFixedSize(30, 30)
        self.back_btn.clicked.connect(self.browser.back)

        self.forward_btn = QPushButton("➡")
        self.forward_btn.setFixedSize(30, 30)
        self.forward_btn.clicked.connect(self.browser.forward)

        self.reload_btn = QPushButton("🔄")
        self.reload_btn.setFixedSize(30, 30)
        self.reload_btn.clicked.connect(self.browser.reload)

        # FIX: Navbar at the top without extra space.
        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(5, 5, 5, 5)
        top_layout.setSpacing(5)
        top_layout.addWidget(self.back_btn)
        top_layout.addWidget(self.forward_btn)
        top_layout.addWidget(self.reload_btn)
        top_layout.addWidget(self.url_bar)

        navbar = QWidget()
        navbar.setLayout(top_layout)

        # FIX: No extra space only browser content
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(navbar, 0)
        main_layout.addWidget(self.browser, 1) 

        main_widget = QWidget()
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

    def navigate_to_url(self):
        url = self.url_bar.text()
        if not url.startswith("http"):
            url = "https://" + url
        self.browser.setUrl(QUrl(url))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Browser()
    window.showMaximized()
    sys.exit(app.exec())
