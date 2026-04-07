# Contributing to Shout for Windows

Thanks for your interest in contributing. This is the Windows port of Shout. The macOS version lives at [github.com/aadityamenon29/shout](https://github.com/aadityamenon29/shout).

## Setting up the dev environment

1. Install Python 3.11+ and [uv](https://docs.astral.sh/uv/).
2. Clone the repo and run the setup script:

   ```powershell
   git clone https://github.com/aadityamenon29/shout-windows.git
   cd shout-windows
   powershell -ExecutionPolicy Bypass -File setup.ps1
   ```

3. Run the app:

   ```powershell
   uv run python main.py
   ```

## Project structure

- `main.py` -- system tray app, hotkey listener, orchestration
- `audio.py` -- microphone recording via sounddevice
- `transcriber.py` -- Whisper inference via pywhispercpp
- `paster.py` -- clipboard paste and send-trigger logic
- `permissions.py` -- microphone permission check
- `log.py` -- file-based logging

## Submitting changes

1. Fork the repository and create a branch from `master`.
2. Make your changes. Keep commits focused and descriptive.
3. Test manually on Windows -- hold Right Alt, speak, verify transcription and paste.
4. Open a pull request against `master` with a clear description of what changed and why.

If you are unsure whether a change is in scope, open an issue first to discuss it.
