import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLabel, QFileDialog, QComboBox, QProgressBar, 
                               QTextEdit, QMessageBox, QGroupBox, QGridLayout, QLineEdit)
from PySide6.QtCore import Qt
from app.workers.transcription_worker import TranscriptionWorker
from app.core.audio_converter import AudioConverter
from app.core.transcriber import Transcriber
from app.core.exporter import Exporter

class FilePage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window # Reference to main window to access services
        self.worker = None
        self.current_result = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # File Selection
        file_group = QGroupBox("1. Select Audio or Video File")
        file_layout = QHBoxLayout()
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("color: gray;")
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_label, stretch=1)
        file_layout.addWidget(btn_browse)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)

        # Settings
        settings_group = QGroupBox("2. Transcription Settings")
        settings_layout = QGridLayout()
        
        settings_layout.addWidget(QLabel("Model:"), 0, 0)
        self.model_combo = QComboBox()
        self.model_combo.addItems(["tiny", "base", "small", "medium", "large-v3"])
        # Set default from config later
        if self.main_window:
            self.model_combo.setCurrentText(self.main_window.config_service.config.default_model)
        else:
            self.model_combo.setCurrentText("small")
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
        self.btn_transcribe = QPushButton("Start Transcription")
        self.btn_transcribe.setFixedHeight(40)
        self.btn_transcribe.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold;")
        self.btn_transcribe.clicked.connect(self.start_transcription)
        
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setFixedHeight(40)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self.cancel_transcription)
        
        controls_layout.addWidget(self.btn_transcribe)
        controls_layout.addWidget(self.btn_cancel)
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
        self.btn_export_vtt = QPushButton("Export VTT")
        self.btn_export_vtt.clicked.connect(lambda: self.export("vtt"))
        self.btn_export_json = QPushButton("Export JSON")
        self.btn_export_json.clicked.connect(lambda: self.export("json"))
        
        export_layout.addWidget(self.btn_copy)
        export_layout.addWidget(self.btn_export_txt)
        export_layout.addWidget(self.btn_export_srt)
        export_layout.addWidget(self.btn_export_vtt)
        export_layout.addWidget(self.btn_export_json)
        
        result_layout.addLayout(export_layout)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

        self.selected_file = None
        self.set_export_enabled(False)

    def set_export_enabled(self, enabled):
        self.btn_copy.setEnabled(enabled)
        self.btn_export_txt.setEnabled(enabled)
        self.btn_export_srt.setEnabled(enabled)
        self.btn_export_vtt.setEnabled(enabled)
        self.btn_export_json.setEnabled(enabled)

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Audio/Video File", "", 
            "Media Files (*.mp3 *.wav *.m4a *.mp4 *.mov *.webm);;All Files (*.*)"
        )
        if file_path:
            self.selected_file = file_path
            self.file_label.setText(file_path)
            self.file_label.setStyleSheet("color: black;")

    def start_transcription(self):
        if not self.selected_file:
            QMessageBox.warning(self, "No File", "Please select a file first.")
            return
            
        if not AudioConverter.is_ffmpeg_installed():
            QMessageBox.critical(self, "ffmpeg Missing", 
                                 "ffmpeg is required for audio conversion. Please install it and add to PATH.")
            return

        self.btn_transcribe.setEnabled(False)
        self.btn_cancel.setEnabled(True)
        self.set_export_enabled(False)
        self.text_edit.clear()
        self.current_result = None
        
        # Audio conversion
        self.status_label.setText("Converting audio format...")
        self.progress_bar.setValue(0)
        
        temp_wav = os.path.join(os.path.dirname(self.selected_file), "temp_freespeech_audio.wav")
        try:
            AudioConverter.convert_to_wav(self.selected_file, temp_wav)
        except Exception as e:
            QMessageBox.critical(self, "Conversion Error", str(e))
            self.reset_ui()
            return

        model = self.model_combo.currentText()
        lang = self.lang_combo.currentText()
        prompt = self.prompt_input.text().strip()
        if not prompt:
            prompt = None

        # We must use the transcriber from main_window to reuse the loaded model
        transcriber = self.main_window.transcriber if self.main_window else Transcriber()
        device_pref = self.main_window.config_service.config.inference_device if self.main_window else "auto"
        compute_pref = self.main_window.config_service.config.inference_compute_type if self.main_window else "auto"
        
        self.worker = TranscriptionWorker(
            transcriber,
            temp_wav,
            model,
            lang,
            initial_prompt=prompt,
            device_preference=device_pref,
            compute_type_preference=compute_pref,
        )
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.finished_success.connect(lambda res: self.on_transcription_success(res, temp_wav))
        self.worker.finished_error.connect(lambda err: self.on_transcription_error(err, temp_wav))
        self.worker.start()

    def update_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)

    def on_transcription_success(self, result, temp_wav):
        self.current_result = result
        self.text_edit.setPlainText(result.text)
        self.set_export_enabled(True)
        self.status_label.setText(f"Done. Detected Language: {result.language}")
        self.progress_bar.setValue(100)
        
        # Clean up
        if os.path.exists(temp_wav):
            os.remove(temp_wav)
            
        # Save to history
        if self.main_window and self.main_window.config_service.config.auto_save_history:
            self.main_window.history_service.add_entry(
                source_type="file",
                source_name=os.path.basename(self.selected_file),
                language=result.language,
                model=self.model_combo.currentText(),
                output_text=result.text,
                segments=[s.__dict__ for s in result.segments],
                duration_seconds=result.duration,
                exported_paths=[]
            )
            
        self.reset_ui()

    def on_transcription_error(self, error, temp_wav):
        QMessageBox.critical(self, "Transcription Error", error)
        self.status_label.setText("Failed.")
        if os.path.exists(temp_wav):
            os.remove(temp_wav)
        self.reset_ui()

    def cancel_transcription(self):
        if self.worker:
            self.status_label.setText("Canceling...")
            self.worker.cancel()
            self.btn_cancel.setEnabled(False)

    def reset_ui(self):
        self.btn_transcribe.setEnabled(True)
        self.btn_cancel.setEnabled(False)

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
                elif fmt == "vtt":
                    Exporter.export_vtt([s.__dict__ for s in self.current_result.segments], file_path)
                elif fmt == "json":
                    data = {
                        "text": self.current_result.text,
                        "language": self.current_result.language,
                        "duration": self.current_result.duration,
                        "segments": [s.__dict__ for s in self.current_result.segments]
                    }
                    Exporter.export_json(data, file_path)
                
                self.status_label.setText(f"Exported to {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Export Error", f"Failed to export: {e}")
