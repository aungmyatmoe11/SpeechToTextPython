from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

class HomePage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        title = QLabel("Welcome to FreeSpeech Desktop")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        
        subtitle = QLabel("Select an option from the sidebar to start transcribing.")
        subtitle.setStyleSheet("font-size: 16px; color: gray;")
        
        layout.addWidget(title)
        layout.addWidget(subtitle)
