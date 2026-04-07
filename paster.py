import time

import pyperclip
from pynput.keyboard import Controller, Key

from log import log

_keyboard = Controller()


def _ctrl_v():
    _keyboard.press(Key.ctrl)
    _keyboard.press("v")
    _keyboard.release("v")
    _keyboard.release(Key.ctrl)


def _press_enter():
    _keyboard.press(Key.enter)
    _keyboard.release(Key.enter)


# Trigger words that cause Enter to be pressed after pasting (case-insensitive)
_SEND_TRIGGERS = ("over", "enter", "send")


def process_text(text: str) -> tuple[str, bool]:
    """Check if text ends with a send trigger word. Returns (cleaned_text, should_send)."""
    stripped = text.rstrip(" .")
    for trigger in _SEND_TRIGGERS:
        if stripped.lower().endswith(trigger):
            cleaned = stripped[:-len(trigger)].rstrip(" ,.")
            return cleaned, True
    return text, False


def paste_text(text: str, send: bool = False):
    """Copy text to clipboard, simulate Ctrl+V, and leave text in clipboard for easy re-paste."""
    log.debug("Copying %d chars to clipboard", len(text))
    pyperclip.copy(text)
    time.sleep(0.05)
    _ctrl_v()
    log.debug("Pasted via Ctrl+V")
    if send:
        time.sleep(0.05)
        _press_enter()
        log.debug("Pressed Enter (send=True)")
