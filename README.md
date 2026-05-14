# trackpad-toggler

## The Problem

If you use an Apple Magic Trackpad with multiple Macs, you know the pain: Bluetooth accessories can only be actively paired to one device at a time. Switching between machines means diving into System Settings, manually disconnecting from one Mac, then connecting from the other — every single time. When your workflow constantly switches between machines, this becomes a frustrating, repetitive tax on your day.

## The Solution

`trackpad-toggler` is a tiny Python script that toggles your Magic Trackpad's Bluetooth connection with a single command. If the trackpad is currently connected, it disconnects it (freeing it up for your other Mac to grab). If it's disconnected, it reconnects it. Pair it with a keyboard shortcut or a launcher and switching becomes instant.

Under the hood it uses [`blueutil`](https://github.com/toy/blueutil) — a macOS CLI tool for Bluetooth management — to check connection state and issue connect/disconnect commands by MAC address.

---

## Prerequisites

- macOS
- [blueutil](https://github.com/toy/blueutil)

```bash
brew install blueutil
```

- Python 3.14+
- Your Magic Trackpad's Bluetooth MAC address (find it in **System Settings → Bluetooth → your trackpad → info icon**)

---

## Configuration

The tool looks for `TRACKPAD_MAC` in the following order:

1. **Environment variable** — set it in your shell profile for the simplest setup:
   ```bash
   export TRACKPAD_MAC=AA:BB:CC:DD:EE:FF
   ```

2. **`.env` in the current directory** — useful when running from the project folder:
   ```
   TRACKPAD_MAC=AA:BB:CC:DD:EE:FF
   ```

3. **`~/.trackpad-toggler.env`** — recommended when using the global CLI so it works from any directory:
   ```bash
   echo "TRACKPAD_MAC=AA:BB:CC:DD:EE:FF" > ~/.trackpad-toggler.env
   ```

Replace `AA:BB:CC:DD:EE:FF` with your actual trackpad's MAC address.

---

## Installation

### With uv (recommended)

```bash
uv sync
```

### As a global CLI tool with uv

Install it once and run `trackpad-toggler` from anywhere:

```bash
uv tool install .
```

### With pip

```bash
pip install -e .
```

After either pip install or `uv tool install`, the `trackpad-toggler` command is available globally in your shell.

---

## Usage

### With uv

```bash
uv run trackpad-toggler
```

Or run the module directly:

```bash
uv run python -m trackpad_toggler
```

### With vanilla Python

```bash
python -m trackpad_toggler
```

---

## Automating with a Keyboard Shortcut

For the fastest workflow, bind the command to a hotkey using a tool like [Hammerspoon](https://www.hammerspoon.org/), [Raycast](https://www.raycast.com/), or a shell alias:

```bash
# ~/.zshrc or ~/.bashrc
alias toggle-trackpad="cd /path/to/trackpad-toggler && uv run trackpad-toggler"
```

