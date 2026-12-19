"""A transparent bar with floating pills; terminal popups to match."""

from macintile import bar, widget
from macintile.decoration import Pill
from macintile.lazy import lazy
from macintile.popupstyle import TerminalStyle

# -- palette ------------------------------------------------------------------
BG, FG, DIM, ACCENT, PINK = (
    "#1a1b26",
    "#c0caf5",
    "#565f89",
    "#7aa2f7",
    "#f7768e",
)

# -- styles -------------------------------------------------------------------
POPUP = TerminalStyle(
    background=BG, foreground=FG, dim=DIM, highlight="#283457", border=ACCENT
)
SOLO = Pill(color=BG, radius=10, margin_y=4)  # a pill around one widget
RIGHT = Pill(
    color=BG, radius=10, margin_y=4, group=True
)  # one pill, many widgets


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        widget.AppleLogo(fontsize=15, popup=POPUP, decorations=[SOLO]),
        widget.Spacer(length=4),
        widget.GroupBox(
            active=FG,
            inactive=DIM,
            highlight_method="text",
            this_current_screen_border=PINK,
            this_screen_border=ACCENT,
            other_screen_border=DIM,
            spacing=8,
            decorations=[SOLO],
        ),
        widget.Spacer(length=4),
        widget.CurrentLayout(foreground=ACCENT, decorations=[SOLO]),
        widget.WindowName(fmt="{app}: {name}", foreground=DIM),
        widget.Spacer(),
    ]
    if host.is_work:
        widgets += [
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
                decorations=[RIGHT],
            ),
            widget.TextBox(
                "Cerberus",
                popup=POPUP,
                decorations=[RIGHT],
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    widgets += [
        widget.Wlan(
            format="wifi {percent:2.0%}", popup=POPUP, decorations=[RIGHT]
        ),
        widget.Volume(popup=POPUP, decorations=[RIGHT]),
        widget.Battery(
            format="bat {percent:2.0%}", popup=POPUP, decorations=[RIGHT]
        ),
        widget.ControlCenter(popup=POPUP, decorations=[RIGHT]),
        widget.Spacer(length=4),
        widget.Clock(
            format="%a %d %b  %H:%M", foreground=ACCENT, decorations=[SOLO]
        ),
    ]
    return bar.Bar(widgets, 30, background="#00000000")


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(fontsize=13, foreground=FG, padding=8)
