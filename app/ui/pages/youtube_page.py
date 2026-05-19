import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLabel, QComboBox, QProgressBar, QTextEdit, 
                               QMessageBox, QGroupBox, QGridLayout, QLineEdit, QFileDialog)
from PySide6.QtCore import Qt
from app.workers.youtube_worker import YoutubeWorker
from app.workers.transcription_worker import TranscriptionWorker
from app.core.transcriber import Transcriber
from app.core.exporter import Exporter

class YoutubePage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.youtube_worker = None
        self.transcription_worker = None
        self.current_result = None
        self.downloaded_audio_path = None
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        warning_label = QLabel("Note: Only transcribe videos you own or have permission to process.")
        warning_label.setStyleSheet("color: #e67e22; font-style: italic;")
        layout.addWidget(warning_label)

        # URL Input
        url_group = QGroupBox("1. YouTube URL")
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://www.youtube.com/watch?v=...")
        url_layout.addWidget(self.url_input)
        
        self.btn_download = QPushButton("Download Audio")
        self.btn_download.clicked.connect(self.start_download)
        url_layout.addWidget(self.btn_download)
        
        url_group.setLayout(url_layout)
        layout.addWidget(url_group)

        # Settings
        settings_group = QGroupBox("2. Transcription Settings")
        settings_layout = QGridLayout()
        
        settings_layout.addWidget(QLabel("Model:"), 0, 0)
        self.model_combo = QComboBox()
        self.model_combo.addItems(["tiny", "base", "small", "medium", "large-v3"])
        if self.main_window:
            self.model_combo.setCurrentText(self.main_window.config_service.config.default_model)
        settings_layout.addWidget(self.model_combo, 0, 1)

        settings_layout.addWidget(QLabel("Language:"), 0, 2)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["auto", "en", "my", "zh", "ja", "ko"])
        if self.main_window:
            self.lang_combo.setCurrentText(self.main_window.config_service.config.default_language)
        settings_layout.addWidget(self.lang_combo, 0, 3)

        settings_layout.addWidget(QLabel("Prompt (Optional):"), 1, 0)
        self.prompt_input = QLineEdit()
        self.prompt_input.setPlaceholderText("e.g. Rephrase...")
        settings_layout.addWidget(self.prompt_input, 1, 1, 1, 3)
        
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        # Controls & Progress
        controls_layout = QHBoxLayout()
        self.btn_transcribe = QPushButton("Transcribe Downloaded Audio")
        self.btn_transcribe.setFixedHeight(40)
        self.btn_transcribe.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold;")
        self.btn_transcribe.setEnabled(False)
        self.btn_transcribe.clicked.connect(self.start_transcription)
        
        controls_layout.addWidget(self.btn_transcribe)
        layout.addLayout(controls_layout)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        # Result Area
        result_group = QGroupBox("3. Result")
        result_layout = QVBoxLayout()
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        result_layout.addWidget(self.text_edit)
        
        export_layout = QHBoxLayout()
        self.btn_copy = QPushButton("Copy Text")
        self.btn_copy.clicked.connect(self.copy_text)
        self.btn_export_txt = QPushButton("Export TXT")
        self.btn_export_txt.clicked.connect(lambda: self.export("txt"))
        self.btn_export_srt = QPushButton("Export SRT")
        self.btn_export_srt.clicked.connect(lambda: self.export("srt"))
        
        export_layout.addWidget(self.btn_copy)
        export_layout.addWidget(self.btn_export_txt)
        export_layout.addWidget(self.btn_export_srt)
        
        result_layout.addLayout(export_layout)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        self.set_export_enabled(False)

    def set_export_enabled(self, enabled):
        self.btn_copy.setEnabled(enabled)
        self.btn_export_txt.setEnabled(enabled)
        self.btn_export_srt.setEnabled(enabled)

    def start_download(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Invalid URL", "Please enter a valid YouTube URL.")
            return

        self.btn_download.setEnabled(False)
        self.url_input.setEnabled(False)
        self.btn_transcribe.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("Extracting info and downloading...")

        output_dir = self.main_window.config_service.config.output_folder if self.main_window else os.path.expanduser("~")
        
        self.youtube_worker = YoutubeWorker(url, output_dir)
        self.youtube_worker.progress_updated.connect(self.update_progress)
        self.youtube_worker.finished_success.connect(self.on_download_success)
        self.youtube_worker.finished_error.connect(self.on_download_error)
        self.youtube_worker.start()

    def update_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)

    def on_download_success(self, file_path):
        self.downloaded_audio_path = file_path
        self.status_label.setText(f"Download complete: {os.path.basename(file_path)}")
        self.progress_bar.setValue(100)
        
        self.btn_download.setEnabled(True)
        self.url_input.setEnabled(True)
        self.btn_transcribe.setEnabled(True)

    def on_download_error(self, error):
        QMessageBox.critical(self, "Download Error", error)
        self.status_label.setText("Download failed.")
        
        self.btn_download.setEnabled(True)
        self.url_input.setEnabled(True)

    def start_transcription(self):
        if not self.downloaded_audio_path or not os.path.exists(self.downloaded_audio_path):
            QMessageBox.warning(self, "File Not Found", "Downloaded audio not found.")
            return

        self.btn_download.setEnabled(False)
        self.btn_transcribe.setEnabled(False)
        self.set_export_enabled(False)
        self.text_edit.clear()
        self.current_result = None
        
        self.status_label.setText("Transcribing...")
        self.progress_bar.setValue(0)

        model = self.model_combo.currentText()
        lang = self.lang_combo.currentText()
        prompt = self.prompt_input.text().strip()
        if not prompt:
            prompt = None

        transcriber = self.main_window.transcriber if self.main_window else Transcriber()
        device_pref = self.main_window.config_service.config.inference_device if self.main_window else "auto"
        compute_pref = self.main_window.config_service.config.inference_compute_type if self.main_window else "auto"
        
        self.transcription_worker = TranscriptionWorker(
            transcriber,
            self.downloaded_audio_path,
            model,
            lang,
            initial_prompt=prompt,
            device_preference=device_pref,
            compute_type_preference=compute_pref,
        )
        self.transcription_worker.progress_updated.connect(self.update_progress)
        self.transcription_worker.finished_success.connect(self.on_transcription_success)
        self.transcription_worker.finished_error.connect(self.on_transcription_error)
        self.transcription_worker.start()

    def on_transcription_success(self, result):
        self.current_result = result
        self.text_edit.setPlainText(result.text)
        self.set_export_enabled(True)
        self.status_label.setText(f"Done. Detected Language: {result.language}")
        self.progress_bar.setValue(100)
        self.btn_download.setEnabled(True)
        self.btn_transcribe.setEnabled(True)
        
        # Save to history
        if self.main_window and self.main_window.config_service.config.auto_save_history:
            self.main_window.history_service.add_entry(
                source_type="youtube",
                source_name=os.path.basename(self.downloaded_audio_path),
                language=result.language,
                model=self.model_combo.currentText(),
                output_text=result.text,
                segments=[s.__dict__ for s in result.segments],
                duration_seconds=result.duration,
                exported_paths=[]
            )
            
        # Clean up temp file if not keep
        if self.main_window and not self.main_window.config_service.config.keep_temp_files:
            try:
                os.remove(self.downloaded_audio_path)
            except:
                pass

    def on_transcription_error(self, error):
        QMessageBox.critical(self, "Transcription Error", error)
        self.status_label.setText("Transcription failed.")
        self.btn_download.setEnabled(True)
        self.btn_transcribe.setEnabled(True)

    def copy_text(self):
        if self.current_result:
            from PySide6.QtGui import QGuiApplication
            clipboard = QGuiApplication.clipboard()
            clipboard.setText(self.current_result.text)
            self.status_label.setText("Copied to clipboard.")

    def export(self, fmt: str):
        if not self.current_result:
            return
            
        default_dir = self.main_window.config_service.config.output_folder if self.main_window else ""
        file_path, _ = QFileDialog.getSaveFileName(
            self, f"Export {fmt.upper()}", default_dir, f"{fmt.upper()} Files (*.{fmt})"
        )
        
        if file_path:
            try:
                if fmt == "txt":
                    Exporter.export_txt(self.current_result.text, file_path)
                elif fmt == "srt":
                    Exporter.export_srt([s.__dict__ for s in self.current_result.segments], file_path)
                self.status_label.setText(f"Exported to {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export: {e}")
