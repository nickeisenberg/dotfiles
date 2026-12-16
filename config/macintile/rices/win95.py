"""Windows 95: a grey taskbar-like strip, raised buttons, win95 popups."""

from macintile import bar, widget
from macintile.decoration import Border, Pill
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

grey, navy = "#c0c0c0", "#000080"
# MS Sans Serif, Windows 95's own UI font (its TrueType version ships with
# macOS; regular only, so bold text shows regular)
FONT = "Microsoft Sans Serif"
widget_defaults = dict(font=FONT, fontsize=12, foreground="#000000", padding=7)

# a taskbar: along the bottom, its menus opening upward
position = "bottom"
wallpaper = "windows95.jpeg"  # in ../assets

popup = RetroStyle(theme="win95", font=FONT, fontsize=12)
# a raised button: a grey face with a dark outline
button = [
    Pill(color=grey, radius=0, margin_y=3, border="#808080", border_width=1),
]
# the sunken tray of the taskbar
tray = Border(color="#808080", width=1, radius=0, margin_x=1, margin_y=3)


def make_bar(work):
    widgets = [
        widget.AppleLogo(
            text="\u2630 Start", fontsize=14, popup=popup, decorations=button
        ),
        widget.GroupBox(
            active="#000000",
            inactive="#808080",
            highlight_method="block",
            this_current_screen_border=navy,
            this_screen_border="#808080",
            other_screen_border="#a0a0a0",
            block_highlight_text_color="#ffffff",
            spacing=3,
        ),
        widget.CurrentLayout(decorations=button),
        widget.WindowName(fmt="{app} - {name}", decorations=button),
        widget.Spacer(),
    ]
    if work:
        widgets += [
            widget.VPN(
                update_interval=5,
                connected_foreground="#008000",
                disconnected_foreground="#808080",
                decorations=[tray],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                popup=popup,
                decorations=[tray],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Wlan(format="{percent:2.0%}", popup=popup, decorations=[tray]),
        widget.Volume(popup=popup, decorations=[tray]),
        widget.Battery(format="{percent:2.0%}", popup=popup, decorations=[tray]),
        widget.ControlCenter(popup=popup, decorations=[tray]),
        widget.Clock(format="%-I:%M %p", decorations=[tray]),
    ]
    return bar.Bar(widgets, 26, background=grey)
