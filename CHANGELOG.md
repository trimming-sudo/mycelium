# Changelog

All notable changes to mycelium are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

## [2.6.0] - 2026-12-05

### Added

- A settings panel (`S` or `--settings`) for changing theme, colony spacing,
  growth speed, decay and target FPS live, with `Enter` to save and `Esc` to
  cancel.
- Saved settings in the per-user config file (`~/.config/mycelium/config.json`
  on POSIX, `%APPDATA%\mycelium\config.json` on Windows), loaded on startup.
- `--no-config` to ignore saved settings for one run.
- Presets `calm`, `balanced`, `bloom` and `chaos`, selectable with
  `--preset NAME` or from the settings panel.
- PNG snapshots with `s`: the current frame is written as a 4× upscaled image
  using only the standard library.
- `--list` now prints preset names as well as theme names.
- Unit tests for the PNG writer, preset data and config round-tripping.

### Changed

- Command-line defaults are resolved after reading the config file, so saved
  settings apply automatically while explicit flags still take precedence.
- The help overlay lists the settings panel and snapshot keys.

## [2.5.1] - 2026-12-05

### Fixed

- The Windows help overlay no longer advertises mouse and wheel actions that
  the native console cannot deliver; it points at WSL for mouse support
  instead.

## [2.5.0] - 2026-12-05

### Added

- `--cluster X` controls colony spacing from `0.0` (far apart) to `2.0`
  (huddled together), with `1.0` as the balanced default.
- `[` and `]` change colony spacing live; a short toast shows the new value.
- Colony count and farthest-point placement both follow the cluster setting, so
  the change is visible immediately.
- Native Windows support through `msvcrt` and virtual-terminal processing:
  keyboard input, arrows, themes, menus, resize polling and truecolor in
  Windows Terminal.
- AUR packaging: `mycelium-term` and `mycelium-term-git` PKGBUILDs, `.SRCINFO`
  instructions and a local `yay -Bi` install path.
- Windows PowerShell installer and Windows setup notes.
- Windows CI job alongside the Linux test matrix.

### Changed

- The help overlay now lists the colony-spacing keys.
- Mouse capture is skipped on native Windows, where the console API does not
  expose mouse events.
- Signal handlers and console restoration are guarded for Windows.
- README install, requirements, options and troubleshooting sections cover
  AUR and Windows.

### Fixed

- Lowering `--cluster` at runtime removes excess colony sites and their tips
  instead of leaving the old count behind.
- Windows no longer exits with the POSIX-terminal error, and the original
  console mode is restored on exit.

## [2.4.0] - 2026-12-04

### Added

- `aurora`, a new default theme with a violet-to-cyan glow and mint highlights.
- Theme picker overlay (`t`, `Tab`, or `--menu`) with live previews, color
  swatches, arrow-key navigation and scroll windowing for short terminals.
- Help overlay (`?` or `h`) listing every control.
- Left and right arrow keys cycle themes outside the menu.
- `--menu` flag to open the picker on start.
- Animated `docs/demo.gif` in the README, recorded from a real terminal session.

### Changed

- The default theme is now `aurora` instead of `pandora`.
- Arrow keys and mouse events are now parsed from a small input buffer, so
  escape sequences split across reads are handled correctly.
- While a menu is open, clicks no longer drop food, plant colonies or change the
  theme by accident; the wheel scrolls the theme list instead.

### Fixed

- The theme picker no longer leaves an undrawn row or overlaps its hint with the
  bottom border.
- Closing a menu now triggers a full redraw, so no menu cells linger over the
  network.
- `Esc` is distinguished from arrow-key prefixes without losing either one.

## [2.3.0] - 2026-12-01

### Added

- Multiple colonies now grow at once. They are seeded far apart with
  farthest-point sampling, so the web spreads over the whole terminal instead
  of bunching up in the middle.
- Empty regions are re-colonised as old colonies die out, keeping the screen
  covered over time.
- Dropping food (left click or `f`) now rallies every tip: they abandon their
  current task and sprint towards the meal from any distance, for up to nine
  seconds or until it is eaten.
- `farthest_spot` helper and tests for colony placement.

### Changed

- A new colony is planted with three to five tips instead of four to seven.
- Branching limit and colony count now scale with the terminal area.
- Colony anchor points are rescaled on terminal resize.

## [2.2.0] - 2026-12-01

### Added

- Four new themes: `nord`, `gruvbox`, `dracula` and `solarized`.
- `--seed N` option for reproducible colonies.
- `Changelog` project URL and this file.
- Case-insensitive theme names, so `-t NORD` and `-t Nord` both work.

### Changed

- Pulses and spores now advance on simulation time instead of frame count.
  Their speed no longer depends on `--fps`.
- Mouse tracking uses click events instead of all motion events, which keeps
  CPU usage lower.

### Fixed

- The program now exits cleanly when the terminal or output pipe disappears
  instead of raising `BrokenPipeError`.
- Terminal settings and mouse modes are restored even when writing the final
  escape sequence fails.
- Nutrient removal now uses object identity, so nutrients clamped to the same
  edge coordinates cannot remove each other.
- Colony and nutrient spawn coordinates are clamped inside the field.

## [2.1.0] - 2026-12-01

### Added

- Initial public release.
- Chemotaxis, branching, anastomosis and bioluminescent pulses.
- Fruiting bodies, drifting spores and decay/rebirth cycles.
- Seven themes: `pandora`, `cordyceps`, `amethyst`, `catppuccin`, `tokyonight`,
  `toxic` and `crimson`.
- Mouse controls, keyboard controls, transparent background and 24-bit color.
- Packaging metadata, unit tests, CI and documentation.

[2.6.0]: https://github.com/trimming-sudo/mycelium/compare/v2.5.1...v2.6.0
[2.5.1]: https://github.com/trimming-sudo/mycelium/compare/v2.5.0...v2.5.1
[2.5.0]: https://github.com/trimming-sudo/mycelium/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/trimming-sudo/mycelium/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/trimming-sudo/mycelium/compare/v2.2.0...v2.3.0
[2.2.0]: https://github.com/trimming-sudo/mycelium/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/trimming-sudo/mycelium/releases/tag/v2.1.0
