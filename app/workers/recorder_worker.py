from PySide6.QtCore import QThread, Signal
from app.core.recorder import Recorder
import logging
import traceback
import time

logger = logging.getLogger(__name__)

class RecorderWorker(QThread):
    finished_success = Signal(bool)
    finished_error = Signal(str)
    
    def __init__(self, recorder: Recorder, output_path: str):
        super().__init__()
        self.recorder = recorder
        self.output_path = output_path
        self._stop_requested = False

    def run(self):
        try:
            self.recorder.start_recording()
            while not self._stop_requested:
                time.sleep(0.1) # Keep thread alive while recording
            
            success = self.recorder.stop_recording(self.output_path)
            self.finished_success.emit(success)
        except Exception as e:
            logger.error(f"Recording failed: {traceback.format_exc()}")
            self.finished_error.emit(str(e))

    def stop(self):
        self._stop_requested = True
