"""Minimal, polybar-like: a dark bar, coloured underlines, terminal popups
with square borders."""

from macintile import bar, widget
from macintile.decoration import Underline
from macintile.lazy import lazy
from macintile.popupstyle import TerminalStyle

bg, fg, dim = "#0f0f14", "#d0d0d8", "#55556a"
mint, peach, sky, rose = "#8bd5ca", "#f5a97f", "#91d7e3", "#ee99a0"
widget_defaults = dict(font="Menlo", fontsize=12, foreground=fg, padding=8)

popup = TerminalStyle(background=bg, foreground=fg, dim=dim, border=mint,
                      border_style="single")


def line(colour):
    return [Underline(color=colour, width=2, margin_x=4)]


def make_bar(work):
    widgets = [
        widget.AppleLogo(fontsize=14, popup=popup),
        widget.GroupBox(
            active=fg,
            inactive=dim,
            highlight_method="text",
            this_current_screen_border=mint,
            this_screen_border=sky,
            other_screen_border=dim,
            spacing=6,
        ),
        widget.CurrentLayout(foreground=dim),
        widget.WindowName(fmt="{name}", foreground=dim),
        widget.Spacer(),
    ]
    if work:
        widgets += [
            widget.VPN(
                update_interval=5,
                decorations=line(mint),
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "cerberus",
                popup=popup,
                decorations=line(rose),
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Wlan(format="net {percent:2.0%}", popup=popup, decorations=line(sky)),
        widget.Volume(popup=popup, decorations=line(peach)),
        widget.Battery(format="bat {percent:2.0%}", popup=popup, decorations=line(mint)),
        widget.ControlCenter(popup=popup),
        widget.Clock(format="%H:%M", decorations=line(rose)),
    ]
    return bar.Bar(widgets, 24, background=bg)
