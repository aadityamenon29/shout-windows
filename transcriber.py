import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError

from pywhispercpp.model import Model

from log import log

MODEL_DIR = os.path.join(
    os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
    "shout", "models",
)
MODEL_NAME = "ggml-small.en.bin"
TRANSCRIBE_TIMEOUT = 30  # seconds

_model: Model | None = None
_lock = threading.Lock()
_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="whisper")


def get_model() -> Model:
    global _model
    with _lock:
        if _model is None:
            model_path = os.path.join(MODEL_DIR, MODEL_NAME)
            if not os.path.exists(model_path):
                raise FileNotFoundError(
                    f"Whisper model not found at {model_path}\n"
                    "Run: .\\setup.ps1"
                )
            log.info("Loading Whisper model: %s", MODEL_NAME)
            t0 = time.monotonic()
            _model = Model(model_path, print_realtime=False, print_progress=False)
            log.info("Whisper model loaded in %.2fs", time.monotonic() - t0)
        return _model


def transcribe(wav_path: str) -> str:
    model = get_model()
    file_size = os.path.getsize(wav_path)
    log.info("Starting Whisper inference on %s (%.1f KB)", wav_path, file_size / 1024)
    t0 = time.monotonic()

    future = _executor.submit(model.transcribe, wav_path)
    try:
        segments = future.result(timeout=TRANSCRIBE_TIMEOUT)
    except TimeoutError:
        log.error("Whisper inference timed out after %ds for %s",
                  TRANSCRIBE_TIMEOUT, wav_path)
        raise RuntimeError(
            f"Transcription timed out after {TRANSCRIBE_TIMEOUT}s"
        ) from None

    elapsed = time.monotonic() - t0
    text = " ".join(seg.text.strip() for seg in segments).strip()
    log.info("Whisper inference completed in %.2fs, %d segment(s), %d chars",
             elapsed, len(segments), len(text))
    log.debug("Segments: %s", [(s.t0, s.t1, s.text.strip()) for s in segments])
    return text
