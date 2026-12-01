# Changelog

All notable changes to mycelium are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/).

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

[2.2.0]: https://github.com/trimming-sudo/mycelium/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/trimming-sudo/mycelium/releases/tag/v2.1.0
