# Themes

Bar themes for config.py, which runs the active one with `runpy`. Each file
defines:

- `make_bar(host)`: builds one screen's `Bar`. `host` has `is_work` (add the
  VPN and Cerberus widgets), `terminal` and `browser` (shell commands).
- `widget_defaults`: default widget options.
- `position` (optional): `"top"` (default) or `"bottom"`.
- `wallpaper` (optional): relative to the config folder (default:
  `assets/wallpapers/house-on-river.jpg`).

Each file is laid out the same way: palette, styles, helpers, `make_bar`,
then the settings above.

The active theme comes from `$MACINTILE_THEME`, or else the name in
`~/.local/state/macintile/theme`, or else the first in `THEMES` (config.py).
mod+control+t moves to the next one and reloads.
