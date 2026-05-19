from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLabel, QComboBox, QCheckBox, QLineEdit, QFileDialog,
                               QFormLayout, QMessageBox)
import os

class SettingsPage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        
        title = QLabel("Settings")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)

        form_layout = QFormLayout()

        # Default Model
        self.model_combo = QComboBox()
        self.model_combo.addItems(["tiny", "base", "small", "medium", "large-v3"])
        form_layout.addRow("Default Model:", self.model_combo)

        # Default Language
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["auto", "en", "my", "zh", "ja", "ko"])
        form_layout.addRow("Default Language:", self.lang_combo)

        # Inference Device
        self.device_combo = QComboBox()
        self.device_combo.addItems(["auto", "cuda", "cpu"])
        form_layout.addRow("Inference Device:", self.device_combo)

        # Inference Compute Type
        self.compute_combo = QComboBox()
        self.compute_combo.addItems(["auto", "float16", "int8", "int8_float16"])
        form_layout.addRow("Compute Type:", self.compute_combo)

        # Output Folder
        folder_layout = QHBoxLayout()
        self.folder_input = QLineEdit()
        self.folder_input.setReadOnly(True)
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_folder)
        folder_layout.addWidget(self.folder_input)
        folder_layout.addWidget(btn_browse)
        form_layout.addRow("Output Folder:", folder_layout)

        # Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["light", "dark", "system"])
        form_layout.addRow("Theme:", self.theme_combo)

        # Auto Save History
        self.auto_save_check = QCheckBox()
        form_layout.addRow("Auto-save History:", self.auto_save_check)

        # Keep Temp Files
        self.keep_temp_check = QCheckBox()
        form_layout.addRow("Keep Temporary Files:", self.keep_temp_check)

        layout.addLayout(form_layout)
        
        # Save Button
        btn_save = QPushButton("Save Settings")
        btn_save.setFixedWidth(150)
        btn_save.clicked.connect(self.save_settings)
        layout.addWidget(btn_save)
        
        layout.addStretch()

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if folder:
            self.folder_input.setText(folder)

    def load_settings(self):
        if not self.main_window:
            return
        config = self.main_window.config_service.config
        self.model_combo.setCurrentText(config.default_model)
        self.lang_combo.setCurrentText(config.default_language)
        self.device_combo.setCurrentText(config.inference_device)
        self.compute_combo.setCurrentText(config.inference_compute_type)
        self.folder_input.setText(config.output_folder)
        self.theme_combo.setCurrentText(config.theme)
        self.auto_save_check.setChecked(config.auto_save_history)
        self.keep_temp_check.setChecked(config.keep_temp_files)

    def save_settings(self):
        if not self.main_window:
            return
            
        self.main_window.config_service.update_config(
            default_model=self.model_combo.currentText(),
            default_language=self.lang_combo.currentText(),
            inference_device=self.device_combo.currentText(),
            inference_compute_type=self.compute_combo.currentText(),
            output_folder=self.folder_input.text(),
            theme=self.theme_combo.currentText(),
            auto_save_history=self.auto_save_check.isChecked(),
            keep_temp_files=self.keep_temp_check.isChecked()
        )
        
        # Apply theme if needed
        self.main_window.apply_theme()
        
        QMessageBox.information(self, "Settings Saved", "Settings have been successfully saved.")

    def showEvent(self, event):
        super().showEvent(event)
        self.load_settings()
