"""One floating bar with rounded ends and a thin outline; terminal
popups with rounded borders to match. Beside the laptop's notch it is two
pieces, one each side."""

from macintile import bar, widget
from macintile.lazy import lazy
from macintile.popupstyle import TerminalStyle

base, surface, fg, dim = "#1e1e2e", "#313244", "#cdd6f4", "#6c7086"
blue, mauve, green, peach = "#89b4fa", "#cba6f7", "#a6e3a1", "#fab387"
widget_defaults = dict(fontsize=13, foreground=fg, padding=7)

popup = TerminalStyle(
    background=base,
    foreground=fg,
    dim=dim,
    highlight=surface,
    border=blue,
    border_style="rounded",
)


def make_bar(work):
    widgets = [
        widget.AppleLogo(fontsize=15, foreground=blue, popup=popup),
        widget.GroupBox(
            active=fg,
            inactive=dim,
            highlight_method="block",
            this_current_screen_border=mauve,
            this_screen_border=surface,
            other_screen_border=surface,
            block_highlight_text_color=base,
            spacing=4,
        ),
        widget.CurrentLayout(foreground=dim),
        widget.WindowName(fmt="{app}: {name}"),
        widget.Spacer(),
    ]
    if work:
        widgets += [
            widget.VPN(
                text=widget.Text("VPN", color=green),
                disconnected_text=widget.Text("VPN", color="#c25670"),
                update_interval=5,
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                popup=popup,
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Wlan(format="wifi {percent:2.0%}", popup=popup),
        widget.Volume(popup=popup),
        widget.Battery(format="bat {percent:2.0%}", foreground=green, popup=popup),
        widget.ControlCenter(popup=popup),
        widget.Clock(format="%a %d %b  %H:%M", foreground=peach),
    ]
    return bar.Bar(
        widgets,
        28,
        background=base,
        margin=6,
        radius=14,
        border=blue,
        border_width=1,
    )
