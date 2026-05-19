import logging
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
                               QStackedWidget, QPushButton, QLabel, QFrame)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont

from app.core.config_service import ConfigService
from app.core.history_service import HistoryService
from app.core.transcriber import Transcriber

from app.ui.pages.home_page import HomePage
from app.ui.pages.file_page import FilePage
from app.ui.pages.microphone_page import MicrophonePage
from app.ui.pages.youtube_page import YoutubePage
from app.ui.pages.history_page import HistoryPage
from app.ui.pages.settings_page import SettingsPage
from app.ui.pages.help_page import HelpPage
from app.ui.pages.benchmark_page import BenchmarkPage

logger = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FreeSpeech Desktop")
        self.setMinimumSize(900, 600)
        self.resize(1024, 768)

        # Core Services
        self.config_service = ConfigService()
        self.history_service = HistoryService()
        self.transcriber = Transcriber()

        self.init_ui()
        self.apply_theme()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        # Title in Sidebar
        title_label = QLabel("FreeSpeech")
        title_label.setObjectName("AppTitle")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        sidebar_layout.addWidget(title_label)
        sidebar_layout.addSpacing(20)

        # Stacked Widget for Pages
        self.stacked_widget = QStackedWidget()

        # Init Pages
        self.pages = {
            "Home": HomePage(),
            "File": FilePage(self),
            "Microphone": MicrophonePage(self),
            "YouTube": YoutubePage(self),
            "Benchmark": BenchmarkPage(self),
            "History": HistoryPage(self),
            "Settings": SettingsPage(self),
            "Help": HelpPage()
        }

        # Add pages and create sidebar buttons
        self.nav_buttons = {}
        for idx, (name, page_widget) in enumerate(self.pages.items()):
            self.stacked_widget.addWidget(page_widget)
            btn = QPushButton(name)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=idx, btn_name=name: self.navigate_to(idx, btn_name))
            self.nav_buttons[name] = btn
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stacked_widget)

        # Set default page
        self.navigate_to(0, "Home")

    def navigate_to(self, index, btn_name):
        self.stacked_widget.setCurrentIndex(index)
        for name, btn in self.nav_buttons.items():
            btn.setChecked(name == btn_name)

    def apply_theme(self):
        theme = self.config_service.config.theme
        # Simple rudimentary styling. In production, we'd load QSS.
        self.setStyleSheet("""
            #Sidebar {
                background-color: #2c3e50;
                color: white;
            }
            #AppTitle {
                color: #ecf0f1;
            }
            #NavButton {
                background-color: transparent;
                color: #ecf0f1;
                border: none;
                padding: 10px;
                text-align: left;
                font-size: 14px;
            }
            #NavButton:hover {
                background-color: #34495e;
                border-radius: 5px;
            }
            #NavButton:checked {
                background-color: #2980b9;
                border-radius: 5px;
                font-weight: bold;
            }
        """)
