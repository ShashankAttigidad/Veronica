# Veronica — hands-free voice assistant

Upgraded version of the project from `Veronica.zip`. It now supports:

- Wake phrases: **hey Veronica**, **Veronica**, **hey Vero**, **Vero**, **OK Vero**, **Veronika**, **Ronica**, **Feronica**
- Continuous hands-free command mode after wake (no typing, no repeated wake word)
- Autonomous WhatsApp messaging for **WhatsApp** and **WhatsApp Business**
- Separate saved Chrome profiles for personal and business WhatsApp (both can stay logged in)
- Internet awareness before online actions
- Windows autostart helper
- Rule-based parsing that works without a paid API

---

## 1. Install these first (safe setup)

**Easiest method:** run `install_everything.bat`. It installs Python and Chrome with Winget if available, creates the virtual environment, installs all packages, and runs the setup check. The manual steps below are only needed if Winget is unavailable.

Install only these two programs:

1. **Python 3.11 or 3.12** — https://www.python.org/downloads/  
   Check **“Add python.exe to PATH”** during installation.
2. **Google Chrome** — https://www.google.com/chrome/

Optional, if you have Winget:

```bat
winget install Python.Python.3.12
winget install Google.Chrome
```

You also need:
- Internet connection for voice recognition, web search, and WhatsApp Web
- A microphone

Selenium Manager normally downloads the matching ChromeDriver automatically. You do **not** need to install ChromeDriver manually.

## 2. Automated safe setup

If you already ran `install_everything.bat`, skip this section.

Extract the zip, open a command prompt in the `Veronica` folder, and run:

```bat
setup.bat
```

This creates a private `.venv` virtual environment, installs only the packages in `requirements.txt`, and runs `check_setup.py`. Do not run the installer as Administrator.

If the checker prints **READY**, start Veronica with:

```bat
run_veronica.bat
```

## 3. First run

```bat
run_veronica.bat
```

Say:

> hey Vero, what time is it?

Veronica replies and stays in hands-free mode until you say **sleep** or **shutdown**.

## 4. WhatsApp setup (one time)

Say a message command, for example:

> hey Veronica, text Mom on WhatsApp saying I'm on my way

Chrome opens with a dedicated profile. Scan the QR code in WhatsApp Web once. Veronica remembers that login for future messages.

For business:

> hey Vero, send John on WhatsApp Business that I will call in ten minutes

A separate Chrome profile is used for WhatsApp Business, so scan its QR code once too.

## 5. Example commands

| Say | Action |
|---|---|
| `hey Veronica, what time is it?` | Speaks current time |
| `hey Vero, what's the date?` | Speaks current date |
| `text Dad on WhatsApp saying call me` | Sends WhatsApp message |
| `send Sara on WhatsApp Business saying meeting moved` | Sends WhatsApp Business message |
| `whatsapp business text Ali that I am running late` | Sends WhatsApp Business message |
| `open WhatsApp` | Opens WhatsApp Web |
| `open WhatsApp Business` | Opens business WhatsApp Web |
| `volume up`, `mute`, `unmute` | System volume control |
| `search weather in Lahore` | Opens top web results |
| `play shape of you` | Plays on YouTube |
| `tell me a joke` | Tells a joke |
| `sleep` | Returns to wake-word listening |
| `shutdown` | Closes Veronica |

## 6. Autostart

Run:

```bat
install_startup.bat
```

Veronica will then launch automatically when you sign in.

## 7. Tuning behavior

Edit `config.py`:

```python
AUTO_SEND_MESSAGES = True      # Send immediately after confirmation
CONFIRM_BEFORE_SEND = True     # Veronica asks "send or cancel" before every message
WAKE_WORDS = [...]             # Add or remove wake phrases
```

## Important notes

- Messages are sent to the **top matching contact** from WhatsApp search. Make sure your contact names are correct.
- Internet is required for Google speech recognition and WhatsApp Web. Local text-to-speech still works offline.
- Voice confirmation is enabled by default. Keep `CONFIRM_BEFORE_SEND = True` so Veronica always asks before sending.
