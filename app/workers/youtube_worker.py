from PySide6.QtCore import QThread, Signal
from app.core.youtube_downloader import YoutubeDownloader
import logging
import traceback

logger = logging.getLogger(__name__)

class YoutubeWorker(QThread):
    progress_updated = Signal(int, str)
    finished_success = Signal(str) # Path to downloaded audio
    finished_error = Signal(str)

    def __init__(self, url: str, output_dir: str):
        super().__init__()
        self.url = url
        self.output_dir = output_dir

    def run(self):
        try:
            self.progress_updated.emit(0, "Starting download...")
            audio_path = YoutubeDownloader.download_audio(
                url=self.url,
                output_dir=self.output_dir,
                progress_callback=self._on_progress
            )
            self.progress_updated.emit(100, "Download complete.")
            self.finished_success.emit(audio_path)
        except Exception as e:
            logger.error(f"YouTube download failed: {traceback.format_exc()}")
            self.finished_error.emit(str(e))

    def _on_progress(self, percent: int, message: str):
        self.progress_updated.emit(percent, message)
