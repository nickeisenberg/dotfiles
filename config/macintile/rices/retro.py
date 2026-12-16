"""Classic Mac: a light grey bar, black text, outlined widgets, Mac popups."""

from macintile import bar, widget
from macintile.decoration import Border
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

wallpaper = "oldscool-mac-wallpaper.png"  # in ../assets
widget_defaults = dict(font="ChiKareGo2", fontsize=16, foreground="#000000", padding=7)

popup = RetroStyle(theme="mac", font="ChiKareGo2", fontsize=16)
box = Border(color="#000000", width=1, radius=0, margin_y=4)


def make_bar(work):
    widgets = [
        widget.AppleLogo(fontsize=14, popup=popup),
        widget.AppMenu(popup=popup),
        widget.GroupBox(
            active="#000000",
            inactive="#808080",
            highlight_method="block",
            this_current_screen_border="#000000",
            this_screen_border="#606060",
            other_screen_border="#b0b0b0",
            block_highlight_text_color="#ffffff",
            spacing=3,
        ),
        widget.CurrentLayout(decorations=[box]),
        widget.Spacer(),
    ]
    if work:
        widgets += [
            widget.VPN(
                update_interval=5,
                connected_foreground="#006400",
                disconnected_foreground="#808080",
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                popup=popup,
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Wlan(format="AirPort {percent:2.0%}", popup=popup),
        widget.Volume(popup=popup),
        widget.Battery(format="{percent:2.0%}", popup=popup),
        widget.Clock(format="%a %-I:%M %p", decorations=[box]),
    ]
    return bar.Bar(widgets, 24, background="#dddddd")
