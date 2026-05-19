from PySide6.QtCore import QThread, Signal
from app.core.transcriber import Transcriber
from app.models.transcription_result import TranscriptionResult
import logging
import traceback

logger = logging.getLogger(__name__)

class TranscriptionWorker(QThread):
    progress_updated = Signal(int, str)
    finished_success = Signal(object) # TranscriptionResult
    finished_error = Signal(str)

    def __init__(
        self,
        transcriber: Transcriber,
        audio_path: str,
        model_size: str,
        language: str,
        initial_prompt: str = None,
        device_preference: str = "auto",
        compute_type_preference: str = "auto",
    ):
        super().__init__()
        self.transcriber = transcriber
        self.audio_path = audio_path
        self.model_size = model_size
        self.language = language
        self.initial_prompt = initial_prompt
        self.device_preference = device_preference
        self.compute_type_preference = compute_type_preference

    def run(self):
        try:
            self.progress_updated.emit(0, "Loading model...")
            result = self.transcriber.transcribe(
                audio_path=self.audio_path,
                model_size=self.model_size,
                language=self.language,
                initial_prompt=self.initial_prompt,
                progress_callback=self._on_progress,
                device_preference=self.device_preference,
                compute_type_preference=self.compute_type_preference,
            )
            self.progress_updated.emit(100, "Done")
            self.finished_success.emit(result)
        except Exception as e:
            logger.error(f"Transcription failed: {traceback.format_exc()}")
            self.finished_error.emit(str(e))

    def _on_progress(self, percent: int, message: str):
        self.progress_updated.emit(percent, message)

    def cancel(self):
        if self.transcriber:
            self.transcriber.cancel()
