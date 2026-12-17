<p align="center">
  <img src="src/digita_facil/assets/logo.svg" width="104" alt="Digita Fácil logo">
</p>

<h1 align="center">Digita Fácil — Auto Typer for Windows</h1>

<p align="center">
  <b>Paste any text and it gets typed for you, in any Windows app.</b><br>
  For when Ctrl+V doesn't work: remote desktops, virtual machines, legacy systems and paste-blocking forms.
</p>

<p align="center">
  <a href="https://github.com/felipedmoura/digita-facil/releases/latest/download/DigitaFacil.exe"><img src="https://img.shields.io/badge/Download%20for%20Windows-DigitaFacil.exe-4F46E5?style=for-the-badge&logo=windows&logoColor=white" alt="Download for Windows"></a>
</p>

<p align="center">
  <a href="https://github.com/felipedmoura/digita-facil/releases/latest"><img src="https://img.shields.io/github/v/release/felipedmoura/digita-facil?color=4F46E5" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/felipedmoura/digita-facil?color=16A34A" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4?logo=windows" alt="Windows 10 and 11">
  <a href="https://github.com/felipedmoura/digita-facil/stargazers"><img src="https://img.shields.io/github/stars/felipedmoura/digita-facil?style=social" alt="Stars"></a>
</p>

<p align="center"><a href="README.md">Português</a> · <b>English</b></p>

<p align="center">
  <img src="docs/demo.gif" width="860" alt="Digita Fácil demo: pasted text is typed automatically in another window, with pause and resume">
</p>

> The interface is in Brazilian Portuguese, but the app types text in **any language and keyboard layout**.

## Why?

Digita Fácil is an **auto typer**: it presses the keys for you, one character at a time,
just like a person typing. Use it where pasting is not possible:

- 🖥️ **Remote desktops**: RDP, VNC, AnyDesk and KVM/IPMI consoles without clipboard sharing.
- 💿 **Virtual machines**: Hyper-V, VirtualBox and VMware without guest tools.
- 🔐 **Paste-blocking fields**: forms, legacy systems, terminals and password prompts.
- 🎬 **Demos and screencasts**: natural, error-free typing on camera.
- ♿ **Accessibility**: enter long texts without repetitive strain.

## Features

- **Floating player that never steals focus.** Pause, resume or cancel without moving your cursor.
- **Live preview** of typed and remaining text, with progress, elapsed and remaining time.
- **Resume from anywhere.** While paused, click any point in the text to continue from there.
- **Global hotkeys:**
  - <kbd>F7</kbd> types your clipboard.
  - <kbd>F8</kbd> starts, pauses and resumes.
  - <kbd>F9</kbd> cancels.
- **Any character.** Accents, symbols and emoji are sent as Unicode keystrokes, independent of the keyboard layout.
- **Speed presets and humanized rhythm**, with optional typos that get corrected with Backspace.
- **Target-specific options:**
  - Shift+Enter for chat apps.
  - Skip indentation for code editors.
  - Compatibility mode for remote desktops and VMs.
- **Safety:**
  - Auto-pauses if the app window itself gets focus.
  - A mouse-corner failsafe pauses immediately.
  - Waits while you hold modifier keys.
- **100% local.** No internet, no accounts, no telemetry. Open source (MIT).

## Download & usage

1. Download **[DigitaFacil.exe](https://github.com/felipedmoura/digita-facil/releases/latest/download/DigitaFacil.exe)**.
   It's portable, with no installation. If SmartScreen warns you, click **More info → Run anyway**.
   It's a new, unsigned app.
2. Paste your text, pick a speed and click **Iniciar digitação** (Start typing), or press <kbd>F8</kbd>.
3. During the countdown, click where the text should be typed.

Shortcut: copy text anywhere, click the target field and press <kbd>F7</kbd>.

## Run from source

```powershell
git clone https://github.com/felipedmoura/digita-facil.git
cd digita-facil
pip install -e .
digita-facil
```

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). If this saved you
time, please ⭐ the repo!
