"""One floating bar with rounded ends and a thin outline; terminal
popups with rounded borders to match. Beside the laptop's notch it is two
pieces, one each side."""

from macintile import bar, widget
from macintile.lazy import lazy
from macintile.popupstyle import TerminalStyle

# -- palette ------------------------------------------------------------------
BASE, SURFACE, FG, DIM = "#1e1e2e", "#313244", "#cdd6f4", "#6c7086"
BLUE, MAUVE, GREEN, PEACH, RED = (
    "#89b4fa",
    "#cba6f7",
    "#a6e3a1",
    "#fab387",
    "#c25670",
)

# -- styles -------------------------------------------------------------------
POPUP = TerminalStyle(
    background=BASE,
    foreground=FG,
    dim=DIM,
    highlight=SURFACE,
    border=BLUE,
    border_style="rounded",
)


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        widget.AppleLogo(fontsize=15, foreground=BLUE, popup=POPUP),
        widget.GroupBox(
            active=FG,
            inactive=DIM,
            highlight_method="block",
            this_current_screen_border=MAUVE,
            this_screen_border=SURFACE,
            other_screen_border=SURFACE,
            block_highlight_text_color=BASE,
            spacing=4,
        ),
        widget.CurrentLayout(foreground=DIM),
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
                text=widget.Text("VPN", color=GREEN),
                disconnected_text=widget.Text("VPN", color=RED),
            ),
            widget.TextBox(
                "Cerberus",
                popup=POPUP,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    widgets += [
        widget.Wlan(format="wifi {percent:2.0%}", popup=POPUP),
        widget.Volume(popup=POPUP),
        widget.Battery(
            format="bat {percent:2.0%}", foreground=GREEN, popup=POPUP
        ),
        widget.ControlCenter(popup=POPUP),
        widget.Clock(format="%a %d %b  %H:%M", foreground=PEACH),
    ]
    return bar.Bar(
        widgets,
        28,
        background=BASE,
        margin=6,
        radius=14,
        border=BLUE,
        border_width=1,
    )


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(fontsize=13, foreground=FG, padding=7)
