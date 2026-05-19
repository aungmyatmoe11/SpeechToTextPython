import sounddevice as sd
import soundfile as sf
import numpy as np
import logging

logger = logging.getLogger(__name__)

class Recorder:
    def __init__(self):
        self.sample_rate = 16000 # Whisper prefers 16kHz
        self.channels = 1
        self._recording = False
        self._audio_data = []
        self._stream = None

    def _callback(self, indata, frames, time, status):
        if status:
            logger.warning(f"Recorder status: {status}")
        if self._recording:
            self._audio_data.append(indata.copy())

    def start_recording(self):
        self._audio_data = []
        self._recording = True
        self._stream = sd.InputStream(
            samplerate=self.sample_rate, 
            channels=self.channels, 
            callback=self._callback
        )
        self._stream.start()
        logger.info("Started recording microphone.")

    def stop_recording(self, output_path: str) -> bool:
        self._recording = False
        if self._stream:
            self._stream.stop()
            self._stream.close()
            self._stream = None
            
        logger.info(f"Stopped recording microphone. Saving to {output_path}")
        
        if not self._audio_data:
            logger.warning("No audio data recorded.")
            return False
            
        # Concatenate array
        audio_concat = np.concatenate(self._audio_data, axis=0)
        
        # Save to WAV
        sf.write(output_path, audio_concat, self.sample_rate)
        return True
