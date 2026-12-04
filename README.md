<div align="center">

<h1>mycelium 🍄</h1>

<p><strong>A living, glowing fungal network that grows in your terminal.</strong></p>

<p>
<a href="https://github.com/trimming-sudo/mycelium/actions/workflows/ci.yml"><img src="https://github.com/trimming-sudo/mycelium/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%2B-3776AB.svg" alt="Python 3.10+"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT license"></a>
<a href="https://github.com/trimming-sudo/mycelium/releases/latest"><img src="https://img.shields.io/github/v/release/trimming-sudo/mycelium" alt="Latest release"></a>
</p>

<a href="https://raw.githubusercontent.com/trimming-sudo/mycelium/main/docs/demo.gif"><img src="https://raw.githubusercontent.com/trimming-sudo/mycelium/main/docs/demo.gif" alt="mycelium demo" width="864"></a>

<p><em>Colonies spread across the screen, food rallies the whole network, and
the theme picker previews new palettes live.</em></p>

</div>

A spore lands and threads creep out of it. They sniff for food, branch, fuse with
each other and flash when they feed. Mushrooms pop up and puff spores into the dark.
The old web slowly fades and a new colony takes over, so the picture never repeats.

Made to be left running in a tmux pane or a tiling WM split, in the spirit of
`cbonsai`, `pipes.sh` and `cmatrix`.

## What's new in 2.4.0

- **A new default look.** The `aurora` theme opens with a violet-to-cyan glow
  and mint highlights, instead of the old teal start.
- **Theme picker.** Press `t` or `Tab` for a centered menu with live previews,
  color swatches and arrow-key navigation. Changes apply instantly.
- **Help overlay.** Press `?` for a compact card with every control.
- **`--menu`** opens the theme picker on start.
- **Input fixes.** Escapes split across reads no longer lose arrow keys or
  mouse events, and the menu no longer leaves shadows or overlaps its hint.
- **README demo.** A recorded GIF now shows the whole thing in action.

See [CHANGELOG.md](CHANGELOG.md) for the full history.

## Features

- **Spreading colonies.** Several colonies grow at once, seeded far apart so the
  web fills the terminal instead of crowding one spot. Empty regions are
  re-colonised as old colonies die out.
- **Growth toward food.** Every tip steers toward the nearest nutrient in range
  and wanders when there is none.
- **Branching.** Tips split off side branches, more often when they sense food.
- **Fusion.** A tip that runs into an already glowing strand stops there and
  fires a pulse of light back.
- **Feeding.** A tip that reaches a nutrient drains it with a bright flash.
  Dropping food rallies every tip to it at more than twice normal speed.
- **Mushrooms.** Fruiting bodies sprout where strands fuse or where food was
  eaten up. They grow a stem and a cap, then release drifting spores.
- **Decay and rebirth.** Everything fades with time. When a colony dies out,
  new spores germinate in the empty parts of the screen.
- **12 color themes**, including Catppuccin, Tokyo Night, Nord, Gruvbox and
  Dracula, with a live preview menu.
- **Reproducible runs.** `--seed N` replays the same starting colony.
- **Transparent background.** Dark cells are left empty, so terminal opacity and
  blur show through.
- **No dependencies.** One Python file, standard library only.

## Requirements

- Linux. macOS and WSL should work too, since it only needs `termios`.
  Native Windows is not supported.
- Python 3.10 or newer.
- A terminal with 24-bit color and UTF-8: kitty, Alacritty, WezTerm, foot,
  Ghostty, Konsole, GNOME Terminal and similar.

## Install

```bash
pipx install git+https://github.com/trimming-sudo/mycelium.git
mycelium
```

If the `mycelium` command is not found, run `pipx ensurepath` and open a new terminal.

To try it without installing:

```bash
git clone https://github.com/trimming-sudo/mycelium.git
cd mycelium
python3 mycelium.py
```

Update:

```bash
pipx install --force git+https://github.com/trimming-sudo/mycelium.git
```

Uninstall:

```bash
pipx uninstall mycelium-term
```

## Usage

```bash
mycelium                   # default aurora theme
mycelium -t cordyceps      # pick a theme
mycelium -t random         # random theme on every start
mycelium --menu            # start with the theme picker open
mycelium -s 1.5            # grow faster
mycelium --decay 0.5       # old strands stay longer, the web gets denser
mycelium --fps 20          # lighter on the CPU
mycelium --seed 42         # reproducible colony
mycelium --no-mouse        # leave the mouse to the terminal
mycelium --list            # print theme names
```

| Option | Default | What it does |
|---|---|---|
| `-t`, `--theme NAME` | `aurora` | Color theme, or `random` |
| `-s`, `--speed X` | `1.0` | Growth speed, from 0.2 to 3.0 |
| `--decay X` | `1.0` | How fast old strands fade, from 0.2 to 3.0 |
| `--fps N` | `28` | Target frame rate, from 10 to 60 |
| `--seed N` | random | Seed for a reproducible colony |
| `--menu` | off | Open the theme picker on start |
| `--no-mouse` | off | Do not capture the mouse |
| `--list` | | Print theme names and exit |
| `-v`, `--version` | | Print the version and exit |

## Themes

| Name | Look |
|---|---|
| `aurora` | violet to cyan glow with mint tips (default) |
| `pandora` | teal and cyan glow |
| `cordyceps` | amber and gold |
| `amethyst` | violet |
| `catppuccin` | Catppuccin Mocha, blue to mauve |
| `tokyonight` | Tokyo Night, blue to teal |
| `toxic` | acid green |
| `crimson` | deep red |
| `nord` | arctic blue and frost |
| `gruvbox` | warm retro amber |
| `dracula` | purple, pink and cyan |
| `solarized` | Solarized Dark, blue and teal |

Press `t` or `Tab` to open the picker. Every theme shows a few of its own
colors, and moving through the list previews it live on the network behind the
menu.

## Controls

| Key or mouse | Action |
|---|---|
| `t`, `Tab` | Open or close the theme picker |
| `?`, `h` | Open the help overlay |
| `↑`, `↓`, `j`, `k` | Move in the theme picker |
| `Enter`, `Space` | Apply the selected theme |
| `Esc` | Close a menu, or quit when no menu is open |
| `←`, `→` | Previous or next theme |
| Left click | Drop food at the cursor and rally every tip to it |
| Right click | Plant a new colony at the cursor |
| Mouse wheel | Previous or next theme |
| `f` | Drop food at a random spot and rally every tip to it |
| `m` | Sprout a mushroom at a random spot |
| `c` or `Space` | Next theme |
| `n` or `r` | Start over with a fresh world |
| `+` and `-` | Faster and slower |
| `p` | Pause |
| `q` or `Ctrl+C` | Quit |

There is no permanent interface: the whole window is the picture, and the menus
only appear when you ask for them.

## How it works

The screen is a grid of brightness values, two per character cell (drawn with
`▀` and `▄`). Everything is painted into that grid, and the grid slowly gets
darker. That is the decay.

Each growing tip moves forward a step at a time. If there is food within range
it turns toward it, otherwise it wanders. Now and then a tip splits off a side
branch. When a tip steps onto a cell that is already bright, it stops there and
sends a pulse of light back. When it gets close to food it drains it. Once the
food is gone, a mushroom can grow on the spot and new food appears elsewhere.

Several colonies are seeded far apart, and when one dies out a new one germinates
in the emptiest region. Dropping food overrides all of that: every tip turns
towards it and runs at more than twice its normal speed until the meal is gone.

Only the cells that changed are redrawn, and dark cells keep the terminal's own
background. In the demo above, that background is the wallpaper behind a
transparent terminal.

## Tips

- Turn on background opacity or blur in your terminal: the web floats over your
  wallpaper.
- For a slow, dense web try `mycelium -s 0.7 --decay 0.5`. For a fast, sparse one
  try `mycelium -s 1.5 --decay 2`.
- Open the theme picker with `t` and flip through a few palettes while the web
  grows; the preview updates immediately.
- It is pure Python. On a very large terminal, lower `--fps` if it uses too much
  CPU.

## Troubleshooting

- **Colors look wrong or banded.** The terminal has no 24-bit color.
  `echo $COLORTERM` should print `truecolor`. Inside tmux you may need
  `set -ga terminal-overrides ",*256col*:Tc"` in `~/.tmux.conf`.
- **The mouse does nothing inside tmux.** Add `set -g mouse on` to `~/.tmux.conf`.
- **The terminal looks broken after the program was killed.** Run `reset`.
- **The menu does not fit.** It adapts to the terminal height and shows a scroll
  window of themes; resize the terminal if it is extremely small.

## Development

The whole program lives in `mycelium.py` and uses only the Python standard
library.

```bash
python3 -m unittest discover -v
python3 mycelium.py --list
python3 mycelium.py --version
```

Lint and formatting checks (CI runs these too):

```bash
python3 -m pip install ruff
ruff check .
ruff format --check .
```

To check that the package installs and the `mycelium` entry point works:

```bash
python3 -m pip install .
mycelium --list
```

The demo GIF is generated from a real pty session, rendered cell by cell and
encoded with ffmpeg. The recorder lives outside the repo; only the result is
committed in `docs/demo.gif`. A shorter social cut, preview cards and launch
copy live in [`docs/promo.md`](docs/promo.md).

## License

MIT. See [LICENSE](LICENSE).
