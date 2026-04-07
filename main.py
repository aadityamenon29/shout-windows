import os
import threading
import time
import winsound

import pystray
from PIL import Image, ImageDraw
from pynput.keyboard import Key, Listener

from audio import AudioRecorder
from log import log
from transcriber import transcribe, get_model
from paster import paste_text, process_text

# Right Alt key on Windows
RIGHT_ALT_KEY = Key.alt_r


def _create_icon_image(color: str) -> Image.Image:
    """Generate a simple colored circle icon for the system tray."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4, 4, size - 4, size - 4], fill=color)
    return img


# Pre-generate tray icons
_ICON_IDLE = _create_icon_image("#4CAF50")       # green
_ICON_RECORDING = _create_icon_image("#F44336")   # red
_ICON_TRANSCRIBING = _create_icon_image("#FF9800") # orange


def _beep(kind: str):
    """Play a system sound in the background."""
    try:
        if kind == "start":
            winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
        elif kind == "done":
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
    except Exception:
        pass


class ShoutApp:
    def __init__(self):
        log.info("Shout app starting")
        self.recorder = AudioRecorder()
        self._recording = False
        self._rec_start = 0.0

        self._status_item = pystray.MenuItem("Status: Idle", None, enabled=False)
        self._quit_item = pystray.MenuItem("Quit", self._quit)

        self._icon = pystray.Icon(
            "shout",
            _ICON_IDLE,
            "Shout - Idle",
            menu=pystray.Menu(
                self._status_item,
                pystray.Menu.SEPARATOR,
                self._quit_item,
            ),
        )

        # Preload Whisper model in background so first transcription is fast
        threading.Thread(target=get_model, daemon=True).start()
        log.info("Shout app initialized")

    def run(self):
        """Start the keyboard listener then run the tray icon (blocks)."""
        self._listener = Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release,
        )
        self._listener.daemon = True
        self._listener.start()
        log.info("Hotkey listener started (Right Alt)")
        self._icon.run()

    def _set_state(self, icon_img: Image.Image, tooltip: str, status: str):
        self._icon.icon = icon_img
        self._icon.title = tooltip
        # Rebuild menu to update the status text
        self._status_item = pystray.MenuItem(f"Status: {status}", None, enabled=False)
        self._icon.menu = pystray.Menu(
            self._status_item,
            pystray.Menu.SEPARATOR,
            self._quit_item,
        )

    def _on_key_press(self, key):
        if key == RIGHT_ALT_KEY and not self._recording:
            self._recording = True
            self._rec_start = time.monotonic()
            self._set_state(_ICON_RECORDING, "Shout - Recording...", "Recording...")
            self.recorder.start()
            _beep("start")
            log.info("Recording started")

    def _on_key_release(self, key):
        if key == RIGHT_ALT_KEY and self._recording:
            rec_duration = time.monotonic() - self._rec_start
            self._recording = False
            self._set_state(_ICON_TRANSCRIBING, "Shout - Transcribing...", "Transcribing...")
            wav_path = self.recorder.stop()
            log.info("Recording stopped after %.2fs, wav=%s", rec_duration, wav_path)
            if wav_path:
                wav_size = os.path.getsize(wav_path)
                log.info("WAV file size: %d bytes (%.1f KB)", wav_size, wav_size / 1024)
                threading.Thread(
                    target=self._transcribe_and_paste,
                    args=(wav_path,),
                    daemon=True,
                ).start()
            else:
                log.warning("No WAV produced (recording too short or no frames)")
                self._set_idle()

    def _transcribe_and_paste(self, wav_path: str):
        t0 = time.monotonic()
        try:
            log.info("Transcription starting for %s", wav_path)
            text = transcribe(wav_path)
            elapsed = time.monotonic() - t0
            log.info("Transcription finished in %.2fs: %r", elapsed, text)
            if text:
                text, send = process_text(text)
                log.debug("After process_text: text=%r, send=%s", text, send)
                paste_text(text, send=send)
                _beep("done")
                log.info("Pasted successfully (send=%s) — total pipeline: %.2fs",
                         send, time.monotonic() - t0)
            else:
                log.warning("Transcription returned empty text after %.2fs", elapsed)
        except Exception as e:
            log.error("Pipeline error after %.2fs: %s", time.monotonic() - t0, e,
                       exc_info=True)
            try:
                self._icon.notify(str(e), "Shout — Transcription Error")
            except Exception:
                pass
        finally:
            try:
                os.unlink(wav_path)
                log.debug("Cleaned up %s", wav_path)
            except OSError as e:
                log.warning("Failed to delete %s: %s", wav_path, e)
            self._set_idle()
            log.debug("State set back to idle")

    def _set_idle(self):
        self._set_state(_ICON_IDLE, "Shout - Idle", "Idle")

    def _quit(self, icon, item):
        log.info("Quit requested")
        if hasattr(self, "_listener"):
            self._listener.stop()
        icon.stop()


if __name__ == "__main__":
    ShoutApp().run()
