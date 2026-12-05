# Windows

mycelium runs natively on Windows 10/11. Windows Terminal is strongly
recommended: it supports 24-bit color, alternate-screen buffers and the Unicode
half blocks the renderer uses.

## Install

Requirements:

- Windows 10 or newer
- Python 3.10+ from [python.org](https://www.python.org/downloads/windows/) or
  `winget install Python.Python.3.12`
- [Windows Terminal](https://aka.ms/terminal)

Recommended, same as on Linux:

```powershell
py -3 -m pip install --user pipx
py -3 -m pipx ensurepath
py -3 -m pipx install git+https://github.com/trimming-sudo/mycelium.git
mycelium
```

Or run the helper from a PowerShell window:

```powershell
git clone https://github.com/trimming-sudo/mycelium.git
cd mycelium
.\packaging\windows\install.ps1
```

If the `mycelium` command is not on `PATH`, run it as a module:

```powershell
py -3 -m mycelium
```

Update:

```powershell
py -3 -m pipx install --force git+https://github.com/trimming-sudo/mycelium.git
```

Uninstall:

```powershell
py -3 -m pipx uninstall mycelium-term
```

## What works

- keyboard input, including arrows, `Esc`, `Tab`, `Enter` and `Ctrl+C`
- all themes, the theme picker, the help overlay and `--menu`
- colony spacing with `--cluster` and the `[` / `]` keys
- terminal resize (the size is polled every frame)
- truecolor output in Windows Terminal

## Mouse

Native Windows consoles do not expose mouse events through `msvcrt`, so mouse
clicks and the wheel are disabled automatically on Windows. Use the keyboard:

| Key | Action |
|---|---|
| `f` | drop food and rally the network |
| `m` | sprout a mushroom |
| `t` / `Tab` | theme picker |
| `[` / `]` | looser / tighter colonies |
| `n` / `r` | new world |
| `+` / `-` | faster / slower |
| `p` | pause |
| `q` / `Esc` | quit |

For mouse support, run the Linux version inside WSL2 with Windows Terminal:

```powershell
wsl
pipx install git+https://github.com/trimming-sudo/mycelium.git
mycelium
```

## Troubleshooting

- **The screen fills with `[?1049h` and color codes.** You are not in a
  VT-capable console. Use Windows Terminal, not the legacy conhost window.
- **The `mycelium` command is not found.** Run `py -3 -m pipx ensurepath`, open
  a new terminal, or use `py -3 -m mycelium`.
- **Colors look flat.** Windows Terminal is required for 24-bit color.
- **The terminal looks broken after a crash.** Close the tab and open a new one.
