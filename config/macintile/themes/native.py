"""The bar as it was before popup styles: solid, white separators, the
standard macOS popups."""

from macintile import bar, widget
from macintile.lazy import lazy

# -- palette ------------------------------------------------------------------
BG = "#1f1f28"
FG = "#c8c8d0"
BRIGHT = "#dcdce4"
DIM = "#6c6c7a"
BLUE = "#7e98e8"


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        widget.AppleLogo(fontsize=15),
        widget.GroupBox(
            active=BRIGHT,
            inactive=DIM,
            highlight_method="block",
            this_current_screen_border="#c25670",
            this_screen_border="#5a6fbf",
            other_screen_border="#3a3a48",
            block_highlight_text_color="#ffffff",
            spacing=5,
        ),
        widget.CurrentLayout(foreground=BLUE),
        widget.WindowName(fmt="{app}: {name}"),
        widget.Spacer(),
    ]
    right = []
    if host.is_work:
        right += [
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
            ),
            widget.TextBox(
                "Cerberus",
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    right += [
        widget.Wlan(format="wifi {percent:2.0%}"),
        widget.Volume(),
        widget.Battery(format="bat {percent:2.0%}"),
        widget.ControlCenter(),
        widget.Clock(format="%a %d %b  %H:%M", foreground=BRIGHT),
    ]
    # white separators between the right-hand widgets
    for i, w in enumerate(right):
        if i:
            widgets.append(
                widget.Sep(foreground="#ffffff", size_percent=60, padding=4)
            )
        widgets.append(w)
    return bar.Bar(widgets, 26, background=BG)


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(fontsize=13, foreground=FG, padding=6)
