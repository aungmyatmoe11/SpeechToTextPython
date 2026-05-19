import logging
from faster_whisper import WhisperModel
from typing import Optional, Callable
from app.models.transcription_result import TranscriptionResult, Segment

logger = logging.getLogger(__name__)

class Transcriber:
    def __init__(self):
        self.model = None
        self.current_model_size = None
        self.current_device = None
        self.current_compute_type = None
        self._canceled = False

    def is_cuda_available(self) -> bool:
        try:
            import ctranslate2
            return ctranslate2.get_cuda_device_count() > 0
        except Exception:
            return False

    def _resolve_inference(self, device_preference: str, compute_type_preference: str) -> tuple[str, str]:
        use_cuda = self.is_cuda_available()

        if device_preference == "cuda":
            if not use_cuda:
                raise RuntimeError("CUDA mode selected, but no CUDA-capable GPU was detected.")
            device = "cuda"
        elif device_preference == "cpu":
            device = "cpu"
        else:
            device = "cuda" if use_cuda else "cpu"

        if compute_type_preference != "auto":
            compute_type = compute_type_preference
        else:
            compute_type = "float16" if device == "cuda" else "int8"

        return device, compute_type

    def _is_cuda_runtime_error(self, error: Exception) -> bool:
        message = str(error).lower()
        cuda_markers = [
            "cublas",
            "cudnn",
            "cuda",
            "cublas64",
            "cannot be loaded",
        ]
        return any(marker in message for marker in cuda_markers)

    def _fallback_to_cpu_model(self) -> None:
        if self.current_model_size is None:
            raise RuntimeError("Cannot fallback to CPU: model size is unknown.")

        logger.warning("Switching to CPU int8 and retrying transcription.")
        self.model = WhisperModel(self.current_model_size, device="cpu", compute_type="int8")
        self.current_device = "cpu"
        self.current_compute_type = "int8"

    def load_model(self, model_size: str, device_preference: str = "auto", compute_type_preference: str = "auto"):
        device, compute_type = self._resolve_inference(device_preference, compute_type_preference)
        if (
            self.model is not None
            and self.current_model_size == model_size
            and self.current_device == device
            and self.current_compute_type == compute_type
        ):
            return  # Model already loaded

        logger.info(f"Loading faster-whisper model: {model_size}")

        logger.info(f"Using device: {device}, compute_type: {compute_type}")

        try:
            self.model = WhisperModel(model_size, device=device, compute_type=compute_type)
            self.current_model_size = model_size
            self.current_device = device
            self.current_compute_type = compute_type
        except Exception as e:
            if device == "cuda" and self._is_cuda_runtime_error(e):
                logger.warning(
                    "CUDA runtime is not ready (%s). Falling back to CPU int8 for reliability.",
                    e,
                )
                self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
                self.current_model_size = model_size
                self.current_device = "cpu"
                self.current_compute_type = "int8"
                return

            logger.error(f"Failed to load model {model_size}: {e}")
            raise

    def cancel(self):
        """Request transcription cancellation."""
        self._canceled = True

    def transcribe(
        self,
        audio_path: str,
        model_size: str,
        language: str = "auto",
        initial_prompt: Optional[str] = None,
        progress_callback: Optional[Callable] = None,
        device_preference: str = "auto",
        compute_type_preference: str = "auto",
    ) -> TranscriptionResult:
        self._canceled = False

        # Load model if not already loaded or size changed
        self.load_model(model_size, device_preference=device_preference, compute_type_preference=compute_type_preference)

        logger.info(f"Starting transcription for {audio_path}")

        # 'auto' is None in faster-whisper
        lang_param = None if language == "auto" else language

        try:
            segments, info = self.model.transcribe(
                audio_path,
                language=lang_param,
                initial_prompt=initial_prompt,
                beam_size=5,
            )
        except Exception as e:
            if self.current_device == "cuda" and self._is_cuda_runtime_error(e):
                logger.warning(
                    "CUDA runtime failed during transcription (%s). Falling back to CPU.",
                    e,
                )
                self._fallback_to_cpu_model()
                segments, info = self.model.transcribe(
                    audio_path,
                    language=lang_param,
                    initial_prompt=initial_prompt,
                    beam_size=5,
                )
            else:
                raise

        logger.info(f"Detected language '{info.language}' with probability {info.language_probability}")

        full_text = []
        result_segments = []

        for segment in segments:
            if self._canceled:
                logger.info("Transcription canceled by user.")
                raise InterruptedError("Transcription was canceled.")

            text = segment.text.strip()
            full_text.append(text)

            result_segments.append(Segment(
                start=segment.start,
                end=segment.end,
                text=text
            ))

            # Send progress if possible
            if progress_callback and info.duration > 0:
                # Progress based on audio duration transcribed so far
                progress = min(100, int((segment.end / info.duration) * 100))
                progress_callback(progress, f"Transcribing... ({progress}%)")

        return TranscriptionResult(
            text=" ".join(full_text),
            language=info.language,
            language_probability=info.language_probability,
            duration=info.duration,
            segments=result_segments
        )
