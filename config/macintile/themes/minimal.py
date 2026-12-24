"""Minimal, polybar-like: a dark bar, coloured underlines, terminal popups
with square borders."""

from macintile import bar, widget
from macintile.decoration import Underline
from macintile.lazy import lazy
from macintile.popupstyle import TerminalStyle

# -- palette ------------------------------------------------------------------
BG, FG, DIM = "#0f0f14", "#d0d0d8", "#55556a"
MINT, PEACH, SKY, ROSE = "#8bd5ca", "#f5a97f", "#91d7e3", "#ee99a0"

# -- styles -------------------------------------------------------------------
POPUP = TerminalStyle(
    background=BG, foreground=FG, dim=DIM, border=MINT, border_style="single"
)


def line(colour):
    """A coloured underline."""
    return [Underline(color=colour, width=2, margin_x=4)]


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        widget.AppleLogo(fontsize=14, popup=POPUP),
        widget.GroupBox(
            active=FG,
            inactive=DIM,
            highlight_method="text",
            this_current_screen_border=MINT,
            this_screen_border=SKY,
            other_screen_border=DIM,
            spacing=6,
        ),
        widget.CurrentLayout(foreground=DIM),
        widget.WindowName(fmt="{name}", foreground=DIM),
        widget.Spacer(),
    ]
    if host.is_work:
        widgets += [
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
                decorations=line(MINT),
            ),
            widget.TextBox(
                "cerberus",
                popup=POPUP,
                decorations=line(ROSE),
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    widgets += [
        widget.Wlan(
            format="net {percent:2.0%}", popup=POPUP, decorations=line(SKY)
        ),
        widget.Volume(popup=POPUP, decorations=line(PEACH)),
        widget.Battery(
            format="bat {percent:2.0%}", popup=POPUP, decorations=line(MINT)
        ),
        widget.ControlCenter(popup=POPUP),
        widget.Clock(format="%H:%M", decorations=line(ROSE)),
    ]
    return bar.Bar(widgets, 24, background=BG)


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(font="Menlo", fontsize=12, foreground=FG, padding=8)
