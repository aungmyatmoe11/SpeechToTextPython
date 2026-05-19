from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableWidget, QTableWidgetItem, QHeaderView, 
                               QMessageBox, QTextEdit)
from PySide6.QtCore import Qt
import os

class HistoryPage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Top controls
        top_layout = QHBoxLayout()
        btn_refresh = QPushButton("Refresh History")
        btn_refresh.clicked.connect(self.load_history)
        btn_clear = QPushButton("Clear All")
        btn_clear.clicked.connect(self.clear_history)
        
        top_layout.addWidget(btn_refresh)
        top_layout.addWidget(btn_clear)
        top_layout.addStretch()
        layout.addLayout(top_layout)
        
        # Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Date", "Source Type", "Source Name", "Language", "Duration (s)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        layout.addWidget(self.table, stretch=1)
        
        # Detail view
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setPlaceholderText("Select an item to view transcription text...")
        layout.addWidget(self.detail_text, stretch=1)
        
        # Bottom controls
        bottom_layout = QHBoxLayout()
        self.btn_delete = QPushButton("Delete Selected")
        self.btn_delete.setEnabled(False)
        self.btn_delete.clicked.connect(self.delete_selected)
        bottom_layout.addWidget(self.btn_delete)
        bottom_layout.addStretch()
        layout.addLayout(bottom_layout)
        
        self.history_data = []

    def load_history(self):
        if not self.main_window:
            return
            
        self.table.setRowCount(0)
        self.detail_text.clear()
        
        self.main_window.history_service.load_history()
        self.history_data = self.main_window.history_service.get_all()
        
        self.table.setRowCount(len(self.history_data))
        for row, item in enumerate(self.history_data):
            # Parse Date to simple string
            date_str = item.get("created_at", "")[:19].replace("T", " ")
            
            self.table.setItem(row, 0, QTableWidgetItem(date_str))
            self.table.setItem(row, 1, QTableWidgetItem(item.get("source_type", "")))
            self.table.setItem(row, 2, QTableWidgetItem(item.get("source_name", "")))
            self.table.setItem(row, 3, QTableWidgetItem(item.get("language", "")))
            self.table.setItem(row, 4, QTableWidgetItem(f"{item.get('duration_seconds', 0):.1f}"))
            
            # Store ID in the first column's data for easy retrieval
            self.table.item(row, 0).setData(Qt.UserRole, item.get("id"))

    def on_selection_changed(self):
        selected = self.table.selectedItems()
        if not selected:
            self.detail_text.clear()
            self.btn_delete.setEnabled(False)
            return
            
        row = selected[0].row()
        item = self.history_data[row]
        self.detail_text.setPlainText(item.get("output_text", ""))
        self.btn_delete.setEnabled(True)

    def delete_selected(self):
        selected = self.table.selectedItems()
        if not selected:
            return
            
        row = selected[0].row()
        item_id = self.table.item(row, 0).data(Qt.UserRole)
        
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     "Are you sure you want to delete this history item?",
                                     QMessageBox.Yes | QMessageBox.No)
                                     
        if reply == QMessageBox.Yes:
            self.main_window.history_service.delete_entry(item_id)
            self.load_history()

    def clear_history(self):
        reply = QMessageBox.question(self, "Confirm Clear All", 
                                     "Are you sure you want to clear ALL history? This cannot be undone.",
                                     QMessageBox.Yes | QMessageBox.No)
                                     
        if reply == QMessageBox.Yes:
            self.main_window.history_service.clear_all()
            self.load_history()

    def showEvent(self, event):
        super().showEvent(event)
        self.load_history()
