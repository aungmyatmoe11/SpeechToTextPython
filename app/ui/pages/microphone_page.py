import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QLabel, QComboBox, QProgressBar, QTextEdit, 
                               QMessageBox, QGroupBox, QGridLayout, QLineEdit)
from PySide6.QtCore import Qt, QTimer
from app.workers.recorder_worker import RecorderWorker
from app.workers.transcription_worker import TranscriptionWorker
from app.core.recorder import Recorder
from app.core.transcriber import Transcriber
from app.core.exporter import Exporter

class MicrophonePage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.recorder = Recorder()
        self.recorder_worker = None
        self.transcription_worker = None
        self.current_result = None
        self.temp_audio_path = os.path.join(
            self.main_window.config_service.config.output_folder if self.main_window else os.path.expanduser("~"),
            "temp_mic_record.wav"
        )
        
        self.recording_time = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Recording Area
        record_group = QGroupBox("1. Record Audio")
        record_layout = QVBoxLayout()
        
        self.timer_label = QLabel("00:00")
        self.timer_label.setStyleSheet("font-size: 32px; font-weight: bold; color: red;")
        self.timer_label.setAlignment(Qt.AlignCenter)
        record_layout.addWidget(self.timer_label)
        
        btn_layout = QHBoxLayout()
        self.btn_record = QPushButton("Start Recording")
        self.btn_record.setFixedHeight(50)
        self.btn_record.setStyleSheet("background-color: #e74c3c; color: white; font-weight: bold; font-size: 16px;")
        self.btn_record.clicked.connect(self.start_recording)
        
        self.btn_stop = QPushButton("Stop Recording")
        self.btn_stop.setFixedHeight(50)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_recording)
        
        btn_layout.addWidget(self.btn_record)
        btn_layout.addWidget(self.btn_stop)
        record_layout.addLayout(btn_layout)
        record_group.setLayout(record_layout)
        layout.addWidget(record_group)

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
        self.btn_transcribe = QPushButton("Transcribe Recording")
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

    def update_timer(self):
        self.recording_time += 1
        mins = self.recording_time // 60
        secs = self.recording_time % 60
        self.timer_label.setText(f"{mins:02d}:{secs:02d}")

    def start_recording(self):
        try:
            import sounddevice as sd
        except ImportError:
            QMessageBox.critical(self, "Dependency Missing", "sounddevice package is required.")
            return

        os.makedirs(os.path.dirname(self.temp_audio_path), exist_ok=True)
        
        self.btn_record.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_transcribe.setEnabled(False)
        self.status_label.setText("Recording...")
        self.recording_time = 0
        self.timer_label.setText("00:00")
        self.timer.start(1000)
        
        self.recorder_worker = RecorderWorker(self.recorder, self.temp_audio_path)
        self.recorder_worker.finished_success.connect(self.on_recording_finished)
        self.recorder_worker.finished_error.connect(self.on_recording_error)
        self.recorder_worker.start()

    def stop_recording(self):
        if self.recorder_worker:
            self.recorder_worker.stop()
        self.timer.stop()
        self.btn_stop.setEnabled(False)
        self.status_label.setText("Saving recording...")

    def on_recording_finished(self, success):
        self.btn_record.setEnabled(True)
        if success:
            self.status_label.setText(f"Recording saved. Ready to transcribe.")
            self.btn_transcribe.setEnabled(True)
        else:
            self.status_label.setText("Recording failed or was empty.")

    def on_recording_error(self, error):
        self.btn_record.setEnabled(True)
        QMessageBox.critical(self, "Recording Error", error)
        self.status_label.setText("Recording failed.")

    def start_transcription(self):
        if not os.path.exists(self.temp_audio_path):
            QMessageBox.warning(self, "File Not Found", "No recording found.")
            return

        self.btn_record.setEnabled(False)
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
        # Microphone-first performance profile:
        # Prefer GPU float16 for lowest latency, fallback to CPU int8.
        use_cuda = transcriber.is_cuda_available()
        device_pref = "cuda" if use_cuda else "cpu"
        compute_pref = "float16" if use_cuda else "int8"
        self.status_label.setText("Transcribing with optimized profile...")
        
        self.transcription_worker = TranscriptionWorker(
            transcriber,
            self.temp_audio_path,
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

    def update_progress(self, percent, message):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)

    def on_transcription_success(self, result):
        self.current_result = result
        self.text_edit.setPlainText(result.text)
        self.set_export_enabled(True)
        transcriber = self.main_window.transcriber if self.main_window else None
        device_used = transcriber.current_device if transcriber else "unknown"
        compute_used = transcriber.current_compute_type if transcriber else "unknown"
        self.status_label.setText(
            f"Done. Detected Language: {result.language}. Engine: {device_used}/{compute_used}"
        )
        self.progress_bar.setValue(100)
        self.btn_record.setEnabled(True)
        self.btn_transcribe.setEnabled(True)
        
        # Save to history
        if self.main_window and self.main_window.config_service.config.auto_save_history:
            self.main_window.history_service.add_entry(
                source_type="microphone",
                source_name="Microphone Recording",
                language=result.language,
                model=self.model_combo.currentText(),
                output_text=result.text,
                segments=[s.__dict__ for s in result.segments],
                duration_seconds=result.duration,
                exported_paths=[]
            )

    def on_transcription_error(self, error):
        QMessageBox.critical(self, "Transcription Error", error)
        self.status_label.setText("Transcription failed.")
        self.btn_record.setEnabled(True)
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
