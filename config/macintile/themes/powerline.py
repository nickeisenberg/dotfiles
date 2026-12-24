"""Powerline: coloured segments joined by arrows; flat popups."""

from macintile import bar, widget
from macintile.decoration import Powerline
from macintile.lazy import lazy
from macintile.popupstyle import FlatStyle

# -- palette ------------------------------------------------------------------
BASE, FG, DARK, GUTTER, DIM = (
    "#282c34",
    "#abb2bf",
    "#1e2127",
    "#3e4451",
    "#5c6370",
)
BLUE, GREEN, PURPLE, RED, YELLOW = (
    "#61afef",
    "#98c379",
    "#c678dd",
    "#e06c75",
    "#e5c07b",
)

# -- styles -------------------------------------------------------------------
POPUP = FlatStyle(background=BASE, foreground=FG, highlight=BLUE)
TO_RIGHT = Powerline(shape="arrow", side="right")
TO_LEFT = Powerline(shape="arrow", side="left")


def segment(bg, fg=DARK):
    """A right-hand segment: its colours and the arrow to its left."""
    return dict(foreground=fg, background=bg, decorations=[TO_LEFT])


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        widget.AppleLogo(
            fontsize=15,
            foreground=DARK,
            background=BLUE,
            popup=POPUP,
            decorations=[TO_RIGHT],
        ),
        widget.GroupBox(
            active=FG,
            inactive=DIM,
            highlight_method="block",
            this_current_screen_border=RED,
            this_screen_border=PURPLE,
            other_screen_border=GUTTER,
            block_highlight_text_color=DARK,
            background=GUTTER,
            spacing=4,
            decorations=[TO_RIGHT],
        ),
        widget.CurrentLayout(
            foreground=DARK, background=PURPLE, decorations=[TO_RIGHT]
        ),
        widget.WindowName(fmt="{app}: {name}"),
        widget.Spacer(),
    ]
    if host.is_work:
        widgets += [
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
                background=GUTTER,
                decorations=[TO_LEFT],
            ),
            widget.TextBox(
                "Cerberus",
                popup=POPUP,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
                **segment(RED),
            ),
        ]
    widgets += [
        widget.Wlan(
            format="wifi {percent:2.0%}", popup=POPUP, **segment(GREEN)
        ),
        widget.Volume(popup=POPUP, **segment(YELLOW)),
        widget.Battery(
            format="bat {percent:2.0%}", popup=POPUP, **segment(PURPLE)
        ),
        widget.ControlCenter(
            background=GUTTER, popup=POPUP, decorations=[TO_LEFT]
        ),
        widget.Clock(format="%a %d %b  %H:%M", **segment(BLUE)),
    ]
    return bar.Bar(widgets, 26, background=BASE)


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(fontsize=13, foreground=FG, padding=7)
