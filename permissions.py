"""Check required permissions on Windows."""

import sys


def check_microphone() -> bool:
    """Check if we can open a microphone stream."""
    try:
        import sounddevice as sd
        stream = sd.InputStream(samplerate=16000, channels=1, dtype="int16")
        stream.start()
        stream.stop()
        stream.close()
        return True
    except Exception:
        return False


def run_checks_cli():
    """Run permission checks and print results to terminal."""
    print("Checking permissions...\n")

    if check_microphone():
        print("  OK: Microphone access")
    else:
        print("  MISSING: Microphone access")
        print("           Shout needs microphone access to record your speech.")
        print("           Go to Settings > Privacy & security > Microphone")
        print("           and make sure your terminal / Python has access.\n")
        return False

    print("\nAll permissions granted. You're good to go!")
    return True


if __name__ == "__main__":
    ok = run_checks_cli()
    sys.exit(0 if ok else 1)
