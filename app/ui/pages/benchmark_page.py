import os
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFileDialog,
    QComboBox,
    QProgressBar,
    QMessageBox,
    QGroupBox,
    QGridLayout,
    QLineEdit,
    QTextEdit,
)
from app.core.audio_converter import AudioConverter
from app.workers.benchmark_worker import BenchmarkWorker


class BenchmarkPage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.worker = None
        self.selected_file = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        file_group = QGroupBox("1. Select Audio/Video File")
        file_layout = QHBoxLayout()
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("color: gray;")
        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_label, stretch=1)
        file_layout.addWidget(btn_browse)
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)

        settings_group = QGroupBox("2. Benchmark Settings")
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
        settings_layout.addWidget(self.prompt_input, 1, 1, 1, 3)
        settings_group.setLayout(settings_layout)
        layout.addWidget(settings_group)

        self.btn_start = QPushButton("Start CPU vs GPU Benchmark")
        self.btn_start.setFixedHeight(40)
        self.btn_start.clicked.connect(self.start_benchmark)
        layout.addWidget(self.btn_start)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        result_group = QGroupBox("3. Benchmark Result")
        result_layout = QVBoxLayout()
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        result_layout.addWidget(self.result_text)
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Audio/Video File",
            "",
            "Media Files (*.mp3 *.wav *.m4a *.mp4 *.mov *.webm);;All Files (*.*)",
        )
        if file_path:
            self.selected_file = file_path
            self.file_label.setText(file_path)
            self.file_label.setStyleSheet("color: black;")

    def start_benchmark(self):
        if not self.selected_file:
            QMessageBox.warning(self, "No File", "Please select a file first.")
            return

        if not AudioConverter.is_ffmpeg_installed():
            QMessageBox.critical(self, "ffmpeg Missing", "ffmpeg is required. Please install and add it to PATH.")
            return

        self.btn_start.setEnabled(False)
        self.progress_bar.setValue(0)
        self.result_text.clear()
        self.status_label.setText("Converting to WAV...")

        temp_wav = os.path.join(os.path.dirname(self.selected_file), "temp_benchmark_audio.wav")
        try:
            AudioConverter.convert_to_wav(self.selected_file, temp_wav)
        except Exception as e:
            QMessageBox.critical(self, "Conversion Error", str(e))
            self.btn_start.setEnabled(True)
            return

        prompt = self.prompt_input.text().strip() or None
        self.worker = BenchmarkWorker(
            audio_path=temp_wav,
            model_size=self.model_combo.currentText(),
            language=self.lang_combo.currentText(),
            initial_prompt=prompt,
        )
        self.worker.progress_updated.connect(self.on_progress)
        self.worker.finished_success.connect(lambda data: self.on_success(data, temp_wav))
        self.worker.finished_error.connect(lambda err: self.on_error(err, temp_wav))
        self.worker.start()

    def on_progress(self, percent: int, message: str):
        self.progress_bar.setValue(percent)
        self.status_label.setText(message)

    def on_success(self, data: dict, temp_wav: str):
        cpu_time = data["cpu_seconds"]
        gpu_time = data["gpu_seconds"]
        speedup = data["speedup"]
        self.result_text.setPlainText(
            f"CPU (int8): {cpu_time:.2f} sec\n"
            f"GPU (float16): {gpu_time:.2f} sec\n"
            f"Speedup: {speedup:.2f}x"
        )
        self.status_label.setText("Benchmark complete.")
        self.progress_bar.setValue(100)
        self.btn_start.setEnabled(True)
        if os.path.exists(temp_wav):
            os.remove(temp_wav)

    def on_error(self, error: str, temp_wav: str):
        QMessageBox.critical(self, "Benchmark Error", error)
        self.status_label.setText("Benchmark failed.")
        self.btn_start.setEnabled(True)
        if os.path.exists(temp_wav):
            os.remove(temp_wav)
