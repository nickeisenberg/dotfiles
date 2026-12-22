"""Classic Mac: a light grey bar, black text, outlined widgets, Mac popups."""

from macintile import bar, widget
from macintile.decoration import Border
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

# -- palette ------------------------------------------------------------------
BG, FG, GREY = "#dddddd", "#000000", "#808080"
FONT = "ChiKareGo2"

# the menu bar's status icons, as in Leopard's: Symbols Nerd Font glyphs
# (in ~/Library/Fonts), black like the text
GLYPH_FONT = "Symbols Nerd Font"
TIME_MACHINE = "\U000f02da"  # nf-md-history
BLUETOOTH = "\U000f00af"  # nf-md-bluetooth
WIFI = "\U000f05a9"  # nf-md-wifi
SPEAKER = "\U000f057e"  # nf-md-volume_high
BATTERY = ""  # nf-fa-battery_full
SPOTLIGHT = ""  # nf-fa-search

# -- styles -------------------------------------------------------------------
POPUP = RetroStyle(theme="mac", font=FONT, fontsize=16)
BOX = Border(color=FG, width=1, radius=0, margin_y=4)
# a status icon: the glyph font, a little smaller than the text
ICON = dict(font=GLYPH_FONT, fontsize=15, padding=6)

# Spotlight: cmd+space, as the magnifier in the menu bar does
SPOTLIGHT_CMD = (
    'osascript -e \'tell application "System Events" to '
    "keystroke space using command down'"
)


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        widget.AppleLogo(fontsize=14, popup=POPUP),
        widget.AppName(popup=POPUP),
        widget.AppMenu(popup=POPUP),
        widget.GroupBox(
            active=FG,
            inactive=GREY,
            highlight_method="block",
            this_current_screen_border=FG,
            this_screen_border="#606060",
            other_screen_border="#b0b0b0",
            block_highlight_text_color="#ffffff",
            spacing=3,
        ),
        widget.CurrentLayout(decorations=[BOX]),
        widget.Spacer(),
    ]
    if host.is_work:
        widgets += [
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
                text=widget.Text("VPN", color="#006400"),
                disconnected_text=widget.Text("VPN", color=GREY),
            ),
            widget.Image(
                app="Cerberus",
                size=20,
                padding=5,
                popup=POPUP,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    widgets += [
        widget.TextBox(
            TIME_MACHINE,
            **ICON,
            mouse_callbacks={"Button1": lazy.spawn("open -a 'Time Machine'")},
        ),
        widget.TextBox(
            BLUETOOTH,
            **ICON,
            mouse_callbacks={"Button1": lazy.open_settings("bluetooth")},
        ),
        widget.Wlan(format=WIFI, popup=POPUP, **ICON),
        widget.Volume(format=SPEAKER, popup=POPUP, **ICON),
        widget.Battery(format=BATTERY, popup=POPUP, **ICON),
        widget.Clock(format="%a %-I:%M %p"),
        widget.TextBox(
            SPOTLIGHT,
            **ICON,
            mouse_callbacks={"Button1": lazy.spawn(SPOTLIGHT_CMD)},
        ),
    ]
    return bar.Bar(widgets, 24, background=BG)


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(font=FONT, fontsize=16, foreground=FG, padding=7)
wallpaper = "assets/wallpapers/retro-mac.png"
