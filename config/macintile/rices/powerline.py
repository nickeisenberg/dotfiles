"""Powerline: coloured segments joined by arrows; flat popups."""

from macintile import bar, widget
from macintile.decoration import Powerline
from macintile.lazy import lazy
from macintile.popupstyle import FlatStyle

base, fg, dark = "#282c34", "#abb2bf", "#1e2127"
blue, green, purple, red, yellow = "#61afef", "#98c379", "#c678dd", "#e06c75", "#e5c07b"
widget_defaults = dict(fontsize=13, foreground=fg, padding=7)

popup = FlatStyle(background=base, foreground=fg, highlight=blue)
to_right = Powerline(shape="arrow", side="right")
to_left = Powerline(shape="arrow", side="left")


def make_bar(work):
    widgets = [
        widget.AppleLogo(fontsize=15, foreground=dark, background=blue,
                         popup=popup, decorations=[to_right]),
        widget.GroupBox(
            active=fg,
            inactive="#5c6370",
            highlight_method="block",
            this_current_screen_border=red,
            this_screen_border=purple,
            other_screen_border="#3e4451",
            block_highlight_text_color=dark,
            background="#3e4451",
            spacing=4,
            decorations=[to_right],
        ),
        widget.CurrentLayout(foreground=dark, background=purple, decorations=[to_right]),
        widget.WindowName(fmt="{app}: {name}"),
        widget.Spacer(),
    ]
    if work:
        widgets += [
            widget.VPN(
                update_interval=5,
                background="#3e4451",
                decorations=[to_left],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                foreground=dark,
                background=red,
                popup=popup,
                decorations=[to_left],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Wlan(format="wifi {percent:2.0%}", foreground=dark, background=green,
                    popup=popup, decorations=[to_left]),
        widget.Volume(foreground=dark, background=yellow, popup=popup,
                      decorations=[to_left]),
        widget.Battery(format="bat {percent:2.0%}", foreground=dark,
                       background=purple, popup=popup, decorations=[to_left]),
        widget.ControlCenter(background="#3e4451", popup=popup, decorations=[to_left]),
        widget.Clock(format="%a %d %b  %H:%M", foreground=dark, background=blue,
                     decorations=[to_left]),
    ]
    return bar.Bar(widgets, 26, background=base)
