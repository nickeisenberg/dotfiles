"""Classic Mac: a light grey bar, black text, outlined widgets, Mac popups."""

from macintile import bar, widget
from macintile.decoration import Border
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

wallpaper = "oldscool-mac-wallpaper.png"  # in ../assets
widget_defaults = dict(font="ChiKareGo2", fontsize=16, foreground="#000000", padding=7)

popup = RetroStyle(theme="mac", font="ChiKareGo2", fontsize=16)
box = Border(color="#000000", width=1, radius=0, margin_y=4)

# the menu bar's status icons, as in Leopard's: Symbols Nerd Font glyphs
# (in ~/Library/Fonts), black like the text
NF = "Symbols Nerd Font"
TIME_MACHINE = "\U000f02da"  # nf-md-history
BLUETOOTH = "\U000f00af"  # nf-md-bluetooth
WIFI = "\U000f05a9"  # nf-md-wifi
SPEAKER = "\U000f057e"  # nf-md-volume_high
BATTERY = "\uf240"  # nf-fa-battery_full
SPOTLIGHT = "\uf002"  # nf-fa-search


# a status icon: the glyph font, a little smaller than the text
icon = dict(font=NF, fontsize=15, padding=6)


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
                text=widget.Text("VPN", color="#006400"),
                disconnected_text=widget.Text("VPN", color="#808080"),
                update_interval=5,
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.Image(
                app="Cerberus",
                size=20,
                padding=5,
                popup=popup,
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.TextBox(
            TIME_MACHINE,
            **icon,
            mouse_callbacks={"Button1": lazy.spawn("open -a 'Time Machine'")},
        ),
        widget.TextBox(
            BLUETOOTH,
            **icon,
            mouse_callbacks={"Button1": lazy.open_settings("bluetooth")},
        ),
        widget.Wlan(format=WIFI, popup=popup, **icon),
        widget.Volume(format=SPEAKER, popup=popup, **icon),
        widget.Battery(format=BATTERY, popup=popup, **icon),
        widget.Clock(format="%a %-I:%M %p"),
        # Spotlight: cmd+space, as the magnifier in the menu bar does
        widget.TextBox(
            SPOTLIGHT,
            **icon,
            mouse_callbacks={
                "Button1": lazy.spawn(
                    'osascript -e \'tell application "System Events" to '
                    "keystroke space using command down'"
                )
            },
        ),
    ]
    return bar.Bar(widgets, 24, background="#dddddd")
