# TermColor Manager

A terminal tool for changing colors in supported Linux CLI/TUI application configurations.

## Installation

```bash
curl -fsSL https://raw.githubusercontent.com/Zaqv/TermColor-Manager/main/install.sh | bash
```

## Color choices

When applying a color, choose one of the following:

- Hexadecimal, for example `#ff0080`.
- RGB, for example `255, 0, 128` or `rgb(255, 0, 128)`.
- One of 40 named color presets (select by name or number).
- Rainbow gradient for Cava. Rainbow is only offered to handlers with native gradient support; currently that is Cava.

The main menu displays the TermColor Manager ASCII banner. Supported tools without native multicolor support are skipped in rainbow mode rather than receiving a misleading single color.

## Automatic updates

On normal interactive startup, TermColor Manager checks GitHub for a newer semantic version tag. The check is short and best-effort: if no newer tag exists, or GitHub/network is unavailable, the normal menu starts. When a newer version is installed, restart the application to use it. You can also run `termcolor update` to perform the check manually.

## Restoring Cava

Restore uses the oldest saved backup, which represents the original configuration before TermColor's first change; the newest backup could itself contain a previously applied color. If TermColor created Cava's config when none existed, restore removes that generated file.

## Development

```bash
python -m unittest discover -s tests
python -m pip install .
termcolor version
```

Version 1.1.0 changes are listed in `RELEASE_NOTES_1.1.0.md`.
