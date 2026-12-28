# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

delegated: Static HTML/CSS/JS under `ui/` served by a standalone Python stdlib server (`serve_ui.py`, no Node build step and no changes to Veronica's existing Python backend files).

## Users

The owner of Veronica (a single Windows desktop user running the assistant locally) sitting at their desk to monitor voice status, test or issue commands, trigger everyday desktop actions, inspect the activity log, and tune assistant behavior.

## Product Purpose

Give Veronica—currently a headless CLI voice assistant (`run_veronica.bat` / `main.py`)—a standalone interactive web frontend running on simulated/demo state so the user can operate, preview, and test Veronica's complete command, voice, quick-action, activity, and configuration experience without altering the existing Python backend.

## Positioning

Unlike generic cloud AI chat interfaces, Veronica is an offline-first, rule-based Windows hands-free voice assistant (`brain/local_parser.py`) with zero paid API keys, multi-variant wake-word detection (`hey Veronica`, `hey Vero`, `OK Vero`, `Veronika`, `Ronica`, `Feronica`, `Veero`), continuous hands-free listening mode, internet-awareness gating for online actions, local SAPI5 TTS feedback, and confirmation-gated autonomous WhatsApp/WhatsApp Business messaging via separate persistent Chrome profiles.

## Operating Context

Used locally on Windows 10/11 beside everyday work (Google Chrome, VS Code, Notepad, File Explorer, Spotify, Discord, system volume controls, YouTube, Wikipedia). Because this build is standalone with simulated/demo state, every voice transition, parsed intent, action response, internet toggle, and setting update runs client-side in the browser and is clearly marked as simulated/demo state where relevant—no real ChromeDriver, microphone, or WhatsApp messages are dispatched by the frontend.

## Capabilities and Constraints

- **Confirmed core workflows:**
  1. Live voice state (idle/wake-listening, wake detected, listening for command, processing/confirming, speaking, sleeping, offline warning), live transcript stream, and manual command input driven by a faithful client-side mirror of `brain/local_parser.py` intents.
  2. Quick action triggers (system volume up/down/mute/unmute, app launchers matching `APP_ALIASES`, YouTube play, Wikipedia search, joke, time/date) and a structured activity log of commands, parsed intents, statuses, and responses.
  3. Settings panel mirroring `config.py`: wake words list (add/remove/toggle), `STT_LANGUAGE`, `AUTO_SEND_MESSAGES`, `CONFIRM_BEFORE_SEND` (with simulated send/cancel confirmation prompt when a WhatsApp message command is run), and simulated internet connectivity status (`INTERNET_CHECK_URL` awareness showing online vs. offline gating).
- **Hard constraints:**
  - Do not modify existing Veronica backend files (`main.py`, `config.py`, `brain/`, `actions/`, `listener/`, `speech/`, `utils/`, `requirements.txt`, or `Veronica-/`).
  - Clearly label simulated/demo state; never fabricate live backend telemetry, real sent messages, or real OS actions.
  - Zero Node build step required to run.
- **Open / undecided facts:**
  - Future wiring of `serve_ui.py` to a live Python WebSocket/HTTP bridge into `Veronica` is out of scope for this build.
  - Dedicated WhatsApp / WhatsApp Business profile QR-pairing dashboard is not a primary required view in this build, though WhatsApp message commands remain testable through the command parser and confirmation flow.

## Brand Commitments

- Name: **Veronica** (short wake name: **Vero**)
- Wake phrases from `config.py`: `veronica`, `veronika`, `ronica`, `feronica`, `vero`, `veero` (with optional `hey`, `hi`, `ok`, `okay`, `hello`).
- Voice: direct, concise, practical desktop assistant copy drawn from `main.py` and `README.md` ("I'm online. Say hey Veronica or hey Vero to start.", "I'm listening.", "Going back to sleep.", "Say send to confirm, or cancel.").

## Evidence on Hand

- `README.md`: feature list, wake words, example commands, setup instructions, config documentation.
- `config.py`: exact wake word list, `STT_LANGUAGE`, `AUTO_SEND_MESSAGES`, `CONFIRM_BEFORE_SEND`, `INTERNET_CHECK_URL`, Chrome profile names.
- `brain/local_parser.py`: exact rule-based intent parser and 40+ `APP_ALIASES`, `VOLUME_PATTERNS`, WhatsApp personal/business parsing rules.
- `main.py`: exact state machine (`wake -> listen -> continuous mode -> confirm -> sleep/shutdown`) and spoken replies.
- `actions/veronica_actions.py`, `actions/system_control.py`, `actions/browser_control.py`, `actions/messaging.py`: real handler behavior and response strings.
- Absence: no existing brand logo, icon pack, screenshots, or visual assets in the repository.

## Product Principles

1. **Make state unmistakable at a glance:** Whether Veronica is waiting for a wake phrase, actively listening, awaiting send confirmation, speaking, sleeping, or offline must never be ambiguous.
2. **Faithful to the real rule engine:** Every simulated command runs through Veronica's actual intent vocabulary and offline/confirmation rules so the UI genuinely mirrors how Veronica works.
3. **Hands-free and low-friction:** Quick actions, keyboard submission, and simulated voice triggers take one click or keypress without modal sprawl.
4. **Honest simulation:** Demo state, simulated actions, and offline gating are transparently indicated—never pretending to touch the real mic, OS volume, or WhatsApp.
5. **Fast and self-contained:** Opens cleanly from a single Python stdlib command with zero npm install or external build pipeline.
