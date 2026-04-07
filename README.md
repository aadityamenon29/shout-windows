# Shout for Windows

Push-to-talk speech-to-text that runs entirely on your machine. Hold a key, speak, release -- your words are transcribed and pasted into whatever app you're using. No cloud, no API keys, no data leaves your computer.

This is the Windows port of [Shout for macOS](https://github.com/aadityamenon29/shout).

## Features

- **On-device transcription** -- powered by [whisper.cpp](https://github.com/ggerganov/whisper.cpp) via pywhispercpp. Nothing is sent to the cloud.
- **Push-to-talk** -- hold Right Alt to record, release to transcribe. No always-on microphone.
- **Auto-paste** -- transcribed text is automatically pasted into your active application via the clipboard.
- **Send triggers** -- end your sentence with "over", "enter", or "send" and Shout will press Enter after pasting, useful for chat apps and messaging.
- **System tray app** -- runs quietly in the background with a color-coded tray icon showing the current state.

## Requirements

- Windows 10 or 11
- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/) (Python package manager)

## Getting Started

1. Clone the repository:

   ```powershell
   git clone https://github.com/aadityamenon29/shout-windows.git
   cd shout-windows
   ```

2. Run the setup script. This installs Python dependencies via `uv`, and downloads the Whisper model (~466 MB) to `%LOCALAPPDATA%\shout\models\`:

   ```powershell
   powershell -ExecutionPolicy Bypass -File setup.ps1
   ```

3. Launch Shout:

   ```powershell
   .\run.bat
   ```

   Shout will appear as a green circle in your system tray (bottom-right corner of the taskbar). You may need to click the up arrow to find it.

## Usage

### Basic workflow

1. Focus the app where you want text to appear (a text editor, chat window, email, etc.).
2. **Hold Right Alt** -- the tray icon turns red and Shout starts recording.
3. **Speak** your text.
4. **Release Right Alt** -- the tray icon turns orange while Shout transcribes, then the text is pasted into your active app and the icon returns to green.

### Tray icon colors

| Color  | Meaning                          |
|--------|----------------------------------|
| Green  | Idle -- ready to record          |
| Red    | Recording                        |
| Orange | Transcribing                     |

### Send triggers

If you want Shout to press Enter after pasting (for sending a chat message, for example), end your sentence with one of these words:

- **"over"**
- **"enter"**
- **"send"**

The trigger word is stripped from the pasted text and Enter is pressed automatically.

### Quitting

Right-click the tray icon and select **Quit**.

## Configuration

Shout stores its data in `%LOCALAPPDATA%\shout\`:

| Path | Contents |
|------|----------|
| `%LOCALAPPDATA%\shout\models\` | Whisper model file (`ggml-small.en.bin`). Downloaded automatically by `setup.ps1`. |
| `%LOCALAPPDATA%\shout\logs\`   | Log files (`shout.log`). Rotated at 5 MB, up to 3 backups kept. |

To use a different Whisper model, replace the `.bin` file in the models directory and update the `MODEL_NAME` constant in `transcriber.py`.

## Troubleshooting

**"Whisper model not found"**
Run `setup.ps1` again to download the model. If the download was interrupted, delete the partial file at `%LOCALAPPDATA%\shout\models\ggml-small.en.bin` and re-run setup.

**Text is not pasting**
Make sure the target application is focused (clicked into) when you release Right Alt. Some applications with elevated privileges may block simulated keyboard input. Try running Shout as Administrator.

**No audio detected / silence**
Check that microphone access is enabled in Settings > Privacy & security > Microphone. Also verify the correct input device is selected in Settings > System > Sound. You can run the permission checker:

```powershell
uv run python permissions.py
```

**Hotkey not responding**
Some applications running as Administrator can intercept keyboard events. Try running Shout as Administrator as well.

**Transcription is slow**
The first transcription after launch may take a few extra seconds while the Whisper model loads. Subsequent transcriptions should be faster. On machines without AVX2 support, inference will be slower.

## License

MIT -- see [LICENSE](LICENSE) for details.
