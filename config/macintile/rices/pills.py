"""A transparent bar with floating pills; terminal popups to match."""

from macintile import bar, widget
from macintile.decoration import Pill
from macintile.lazy import lazy
from macintile.popupstyle import TerminalStyle

bg, fg, dim, accent, pink = "#1a1b26", "#c0caf5", "#565f89", "#7aa2f7", "#f7768e"
widget_defaults = dict(fontsize=13, foreground=fg, padding=8)

popup = TerminalStyle(
    background=bg, foreground=fg, dim=dim, highlight="#283457",
    border=accent,
)
solo = Pill(color=bg, radius=10, margin_y=4)
right = Pill(color=bg, radius=10, margin_y=4, group=True)


def make_bar(work):
    widgets = [
        widget.AppleLogo(fontsize=15, popup=popup, decorations=[solo]),
        widget.Spacer(length=4),
        widget.GroupBox(
            active=fg,
            inactive=dim,
            highlight_method="text",
            this_current_screen_border=pink,
            this_screen_border=accent,
            other_screen_border=dim,
            spacing=8,
            decorations=[solo],
        ),
        widget.Spacer(length=4),
        widget.CurrentLayout(foreground=accent, decorations=[solo]),
        widget.WindowName(fmt="{app}: {name}", foreground=dim),
        widget.Spacer(),
    ]
    if work:
        widgets += [
            widget.VPN(
                update_interval=5,
                decorations=[right],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                popup=popup,
                decorations=[right],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Wlan(format="wifi {percent:2.0%}", popup=popup, decorations=[right]),
        widget.Volume(popup=popup, decorations=[right]),
        widget.Battery(format="bat {percent:2.0%}", popup=popup, decorations=[right]),
        widget.ControlCenter(popup=popup, decorations=[right]),
        widget.Spacer(length=4),
        widget.Clock(format="%a %d %b  %H:%M", foreground=accent, decorations=[solo]),
    ]
    return bar.Bar(widgets, 30, background="#00000000")
