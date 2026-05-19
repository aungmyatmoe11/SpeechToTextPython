import os
import time
from PySide6.QtCore import QThread, Signal
from app.core.transcriber import Transcriber


class BenchmarkWorker(QThread):
    progress_updated = Signal(int, str)
    finished_success = Signal(dict)
    finished_error = Signal(str)

    def __init__(self, audio_path: str, model_size: str, language: str = "auto", initial_prompt: str = None):
        super().__init__()
        self.audio_path = audio_path
        self.model_size = model_size
        self.language = language
        self.initial_prompt = initial_prompt

    def _run_once(self, device: str, compute_type: str) -> float:
        transcriber = Transcriber()
        started = time.perf_counter()
        transcriber.transcribe(
            audio_path=self.audio_path,
            model_size=self.model_size,
            language=self.language,
            initial_prompt=self.initial_prompt,
            device_preference=device,
            compute_type_preference=compute_type,
        )
        ended = time.perf_counter()
        return ended - started

    def run(self):
        try:
            if not os.path.exists(self.audio_path):
                raise FileNotFoundError("Benchmark audio file not found.")

            probe = Transcriber()
            if not probe.is_cuda_available():
                raise RuntimeError("No CUDA-capable GPU detected for benchmark.")

            self.progress_updated.emit(5, "Preparing benchmark...")
            self.progress_updated.emit(20, "Running CPU benchmark (int8)...")
            cpu_time = self._run_once(device="cpu", compute_type="int8")

            self.progress_updated.emit(60, "Running GPU benchmark (float16)...")
            gpu_time = self._run_once(device="cuda", compute_type="float16")

            speedup = (cpu_time / gpu_time) if gpu_time > 0 else 0.0
            self.progress_updated.emit(100, "Benchmark complete.")
            self.finished_success.emit(
                {
                    "cpu_seconds": cpu_time,
                    "gpu_seconds": gpu_time,
                    "speedup": speedup,
                }
            )
        except Exception as e:
            self.finished_error.emit(str(e))
