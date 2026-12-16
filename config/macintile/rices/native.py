"""The bar as it was before popup styles: solid, white separators, the
standard macOS popups."""

from macintile import bar, widget
from macintile.lazy import lazy

widget_defaults = dict(fontsize=13, foreground="#c8c8d0", padding=6)


def make_bar(work):
    widgets = [
        widget.AppleLogo(fontsize=15),
        widget.GroupBox(
            active="#dcdce4",
            inactive="#6c6c7a",
            highlight_method="block",
            this_current_screen_border="#c25670",
            this_screen_border="#5a6fbf",
            other_screen_border="#3a3a48",
            block_highlight_text_color="#ffffff",
            spacing=5,
        ),
        widget.CurrentLayout(foreground="#7e98e8"),
        widget.WindowName(fmt="{app}: {name}"),
        widget.Spacer(),
    ]
    right = []
    if work:
        right += [
            widget.VPN(
                update_interval=5,
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    right += [
        widget.Wlan(format="wifi {percent:2.0%}"),
        widget.Volume(),
        widget.Battery(format="bat {percent:2.0%}"),
        widget.ControlCenter(),
        widget.Clock(format="%a %d %b  %H:%M", foreground="#dcdce4"),
    ]
    for i, w in enumerate(right):
        if i:
            widgets.append(widget.Sep(foreground="#ffffff", size_percent=60, padding=4))
        widgets.append(w)
    return bar.Bar(widgets, 26, background="#1f1f28")
