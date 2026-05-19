import os
import logging
import ffmpeg

logger = logging.getLogger(__name__)

class AudioConverter:
    @staticmethod
    def is_ffmpeg_installed() -> bool:
        """Check if ffmpeg is available in system PATH."""
        try:
            import subprocess
            subprocess.run(["ffmpeg", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    @staticmethod
    def convert_to_wav(input_path: str, output_path: str) -> bool:
        """
        Converts any audio/video file to 16kHz mono WAV suitable for Whisper.
        Returns True if successful, False otherwise.
        """
        if not AudioConverter.is_ffmpeg_installed():
            logger.error("ffmpeg is not installed or not in PATH.")
            raise FileNotFoundError("ffmpeg is required for audio/video conversion but was not found.")

        try:
            # We want 16kHz mono, standard for Whisper
            (
                ffmpeg
                .input(input_path)
                .output(output_path, acodec='pcm_s16le', ac=1, ar='16k', loglevel='error')
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
            return True
        except ffmpeg.Error as e:
            logger.error(f"FFmpeg error: {e.stderr.decode('utf-8') if e.stderr else 'Unknown error'}")
            raise RuntimeError(f"Failed to convert audio: {e.stderr.decode('utf-8') if e.stderr else 'Unknown error'}")
        except Exception as e:
            logger.error(f"Unexpected error during audio conversion: {e}")
            raise
