"""Quick safety/dependency check for Veronica. Uses only the standard library."""

import importlib
import os

REQUIRED_MODULES = [
    ("SpeechRecognition", "speech_recognition"),
    ("pyttsx3", "pyttsx3"),
    ("pyautogui", "pyautogui"),
    ("selenium", "selenium"),
    ("sounddevice", "sounddevice"),
    ("numpy", "numpy"),
    ("pygetwindow", "pygetwindow"),
    ("pywhatkit", "pywhatkit"),
    ("wikipedia", "wikipedia"),
    ("pyjokes", "pyjokes"),
]

CHROME_PATHS = [
    os.path.join(os.getenv("ProgramFiles", ""), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.getenv("ProgramFiles(x86)", ""), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.getenv("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
]


def main():
    print("Veronica setup check")
    print("=" * 40)

    missing = []
    for label, module_name in REQUIRED_MODULES:
        try:
            importlib.import_module(module_name)
            print(f"[OK]      {label}")
        except Exception as exc:
            print(f"[MISSING] {label}: {exc}")
            missing.append(label)

    chrome_found = any(os.path.isfile(path) for path in CHROME_PATHS)
    if chrome_found:
        print("[OK]      Google Chrome")
    else:
        print("[MISSING] Google Chrome (install from https://www.google.com/chrome/)")
        missing.append("Google Chrome")

    try:
        import config

        if config.CONFIRM_BEFORE_SEND:
            print("[OK]      Voice confirmation before sending is ENABLED")
        else:
            print("[WARNING] Voice confirmation is DISABLED")
    except Exception as exc:
        print(f"[MISSING] config.py: {exc}")
        missing.append("config.py")

    print("=" * 40)
    if missing:
        print("NOT READY. Missing: " + ", ".join(missing))
        raise SystemExit(1)

    print("READY. Run run_veronica.bat to start Veronica.")


if __name__ == "__main__":
    main()
