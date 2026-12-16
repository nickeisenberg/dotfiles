# Rices

Bar themes for config.py: each file defines `make_bar(work)` (work: add the
work machine's VPN and Cerberus widgets) and `widget_defaults`, and may set
`position = "bottom"` for a bar along the bottom (default: `"top"`) and
`wallpaper`, a file in `../assets/` set with the rice (default:
`house-on-river.jpg`).
config.py loads the one named in `~/.local/state/macintile/rice` (default: `native`);
mod+control+t moves to the next one and reloads.

Order: native, floating, pills, powerline, minimal, retro, win95.
