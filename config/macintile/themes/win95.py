"""Windows 95: a grey taskbar, a flag Start button, quick-launch icons,
the groups, and a sunken tray with the volume and the clock."""

import os

from macintile import bar, widget
from macintile.decoration import Border, Pill
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

# -- palette ------------------------------------------------------------------
GREY, SHADOW, FG = "#c0c0c0", "#808080", "#000000"
# MS Sans Serif, Windows 95's own UI font (its TrueType version ships with
# macOS; regular only, so bold text shows regular)
FONT = "Microsoft Sans Serif"
# the original Windows icons, as <name>.png
ICONS = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "assets", "icons", "win95"
)

# -- styles -------------------------------------------------------------------
POPUP = RetroStyle(theme="win95", font=FONT, fontsize=12)
# a raised grey button; group=True: consecutive widgets share one
BUTTON = Pill(
    color=GREY, radius=0, margin_y=3, border=SHADOW, border_width=1, group=True
)
# the sunken tray: one box around the status icons and the clock
TRAY = Border(
    color=SHADOW, width=1, radius=0, margin_x=1, margin_y=3, group=True
)


# -- helpers ------------------------------------------------------------------
def icon(name, size=20):
    """One of the original Windows icons, as a picture inside a widget."""
    return widget.Picture(os.path.join(ICONS, name + ".png"), size=size)


def launcher(name, cmd):
    """A quick-launch icon: click it to run ``cmd``."""
    return widget.Image(
        os.path.join(ICONS, name + ".png"),
        size=24,
        padding=3,
        mouse_callbacks={"Button1": lazy.spawn(cmd)},
    )


def groove():
    """The etched line between the taskbar's sections."""
    return widget.Sep(foreground=SHADOW, size_percent=65, padding=4)


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        # Start: the flag and the label, one widget, so the Apple menu
        # opens under the whole button
        widget.AppleLogo(
            [icon("start"), " Start"],
            padding=5,
            popup=POPUP,
            decorations=[BUTTON],
        ),
        groove(),
        # quick launch
        launcher("outlook_express", "open -a 'Microsoft Outlook'"),
        launcher("internet_explorer", host.browser),
        launcher("msdos", host.terminal),
        launcher("folder", "open ~"),
        groove(),
        # the groups, centred between the icons and the tray (a Spacer
        # each side shares the free room equally); the shown one pressed in
        widget.Spacer(),
        widget.GroupBox(
            active=FG,
            inactive=SHADOW,
            highlight_method="block",
            this_current_screen_border="#a0a0a0",
            this_screen_border="#b0b0b0",
            other_screen_border="#b0b0b0",
            block_highlight_text_color=FG,
            spacing=3,
            decorations=[BUTTON],
        ),
        widget.CurrentLayout(decorations=[BUTTON]),
        widget.Spacer(),
    ]
    # the tray: work's VPN and Cerberus (on the work machine), Wi-Fi, the
    # battery, the volume and the clock, side by side in one sunken box
    if host.is_work:
        widgets += [
            # Dial-Up Networking, as a 1997 VPN was: faded while off;
            # click it to connect
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
                text=icon("vpn"),
                padding=5,
                decorations=[TRAY],
            ),
            # Cerberus: the app's own icon; click it for its menu
            widget.Image(
                app="Cerberus",
                size=20,
                padding=5,
                popup=POPUP,
                decorations=[TRAY],
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    widgets += [
        # Wi-Fi: Windows 95 had none, so its modem: faded while not
        # joined to a network, crossed out in red with Wi-Fi off. Click
        # it for Wi-Fi on/off, the network and the Wi-Fi settings
        widget.Wlan(
            format="{icon}",
            icons=[icon("modem")],
            disconnected_message=icon("modem").faded(0.4),
            off_message=icon("modem_off"),
            padding=5,
            popup=POPUP,
            decorations=[TRAY],
        ),
        # the battery: Windows 95's own tray icons by the charge (low,
        # with its red "!", below 10%; half below 50%; full); no
        # percentage. Click it for the charge, the power source and the
        # time left
        widget.Battery(
            format="{icon}",
            icons=[
                icon("battery_low"),
                icon("battery_half"),
                icon("battery_full"),
            ],
            thresholds=[0.1, 0.5],
            padding=5,
            popup=POPUP,
            decorations=[TRAY],
        ),
        # the speaker (muted: crossed out); a click opens the volume menu
        widget.Volume(
            format="{icon}",
            icons=[icon("volume")],
            mute_message=icon("volume_muted"),
            padding=5,
            popup=POPUP,
            decorations=[TRAY],
        ),
        widget.Clock(format="%-I:%M %p", padding=6, decorations=[TRAY]),
    ]
    return bar.Bar(widgets, 40, background=GREY)


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(font=FONT, fontsize=16, foreground=FG, padding=7)
# a taskbar: along the bottom, its menus opening upward
position = "bottom"
wallpaper = "assets/wallpapers/win95-teal.png"  # the plain #008080 desktop
