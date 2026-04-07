import os
import tempfile
import threading
import wave

import numpy as np
import sounddevice as sd

from log import log

SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"
MIN_DURATION = 0.5


class AudioRecorder:
    def __init__(self):
        self._frames: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None
        self._lock = threading.Lock()

    def start(self):
        with self._lock:
            self._frames = []
            log.debug("Opening audio stream (rate=%d, channels=%d)", SAMPLE_RATE, CHANNELS)
            self._stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                callback=self._callback,
            )
            self._stream.start()
            log.debug("Audio stream started")

    def _callback(self, indata, frames, time_info, status):
        self._frames.append(indata.copy())

    def stop(self) -> str | None:
        """Stop recording and return path to WAV file, or None if too short."""
        with self._lock:
            if self._stream is None:
                log.warning("stop() called but no stream is active")
                return None
            self._stream.stop()
            self._stream.close()
            self._stream = None
            log.debug("Audio stream closed")

            if not self._frames:
                log.warning("No audio frames captured")
                return None

            audio = np.concatenate(self._frames)
            duration = len(audio) / SAMPLE_RATE
            log.info("Audio captured: %.2fs, %d frames, %d samples",
                     duration, len(self._frames), len(audio))
            if duration < MIN_DURATION:
                log.warning("Audio too short (%.2fs < %.2fs minimum), discarding",
                            duration, MIN_DURATION)
                return None

            tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            with wave.open(tmp.name, "wb") as wf:
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(2)  # int16 = 2 bytes
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes(audio.tobytes())
            file_size = os.path.getsize(tmp.name)
            log.info("WAV written: %s (%.1f KB)", tmp.name, file_size / 1024)
            return tmp.name
