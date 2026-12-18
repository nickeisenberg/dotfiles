"""Windows 95: a grey taskbar, a flag Start button, quick-launch icons,
the groups, and a sunken tray with the volume and the clock."""

import os

from macintile import bar, widget
from macintile.decoration import Border, Pill
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

grey, navy = "#c0c0c0", "#000080"
# MS Sans Serif, Windows 95's own UI font (its TrueType version ships with
# macOS; regular only, so bold text shows regular)
FONT = "Microsoft Sans Serif"
widget_defaults = dict(font=FONT, fontsize=16, foreground="#000000", padding=7)

# a taskbar: along the bottom, its menus opening upward
position = "bottom"
wallpaper = "win95-teal.png"  # in ../assets: the plain #008080 desktop

popup = RetroStyle(theme="win95", font=FONT, fontsize=12)
# the Start button: the flag and "Start" share one raised grey button
start_button = Pill(
    color=grey, radius=0, margin_y=3, border="#808080", border_width=1, group=True
)
group_box = Pill(
    color=grey, radius=0, margin_y=3, border="#808080", border_width=1, group=True
)
# the sunken tray: one box around the volume and the clock
tray = Border(color="#808080", width=1, radius=0, margin_x=1, margin_y=3, group=True)


# the quick-launch pictures: the original Windows icons, kept out of the
# repo (Microsoft's artwork) in ORIGINALS as <name>.png, or else our own
# pixel art in ../assets/win95 (scripts/win95_icons.py draws it)
ORIGINALS = os.path.expanduser("~/.local/share/macintile/win95-icons")
OWN = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "assets", "win95")


def picture(original, own):
    path = os.path.join(ORIGINALS, original + ".png")
    return path if os.path.exists(path) else os.path.join(OWN, own + ".png")


def classic(name):
    """One of the original Windows icons in ORIGINALS, 20pt."""
    return widget.Picture(os.path.join(ORIGINALS, name + ".png"), size=20)


def launcher(original, own, cmd):
    """A quick-launch icon: click it to run ``cmd``."""
    return widget.Image(
        picture(original, own),
        size=24,
        padding=3,
        mouse_callbacks={"Button1": lazy.spawn(cmd)},
    )


def groove():
    """The etched line between the taskbar's sections."""
    return widget.Sep(foreground="#808080", size_percent=65, padding=4)


def make_bar(work):
    box = Border(color="#000000", width=1, radius=0, margin_y=4)
    widgets = [
        # Start: the flag and the label, one widget, so the Apple menu
        # opens under the whole button
        widget.AppleLogo(
            [classic("start"), " Start"],
            padding=5,
            popup=popup,
            decorations=[start_button],
        ),
        groove(),
        # quick launch
        launcher("outlook_express", "mail", "open -a 'Microsoft Outlook'"),
        launcher(
            "internet_explorer",
            "globe",
            "open -na 'Google Chrome' --args --new-window",
        ),
        launcher("msdos", "terminal", "open -na Alacritty"),
        launcher("folder", "folder", "open ~"),
        groove(),
        # the groups, centred between the icons and the tray (a Spacer
        # each side shares the free room equally); the shown one pressed in
        widget.Spacer(),
        widget.GroupBox(
            active="#000000",
            inactive="#808080",
            highlight_method="block",
            this_current_screen_border="#a0a0a0",
            this_screen_border="#b0b0b0",
            other_screen_border="#b0b0b0",
            block_highlight_text_color="#000000",
            spacing=3,
            decorations=[group_box],
        ),
        widget.CurrentLayout(decorations=[group_box]),
        widget.Spacer(),
    ]
    # the tray: work's VPN and Cerberus (on the work machine), the volume
    # and the clock, side by side in one sunken box
    if work:
        widgets += [
            # Dial-Up Networking, as a 1997 VPN was: faded while off;
            # click it to connect
            widget.VPN(
                text=classic("vpn"),
                padding=5,
                update_interval=5,
                decorations=[tray],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            # Cerberus: the app's own icon; click it for its menu
            widget.Image(
                app="Cerberus",
                size=20,
                padding=5,
                popup=popup,
                decorations=[tray],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        # Wi-Fi: Windows 95 had none, so its modem: faded while not
        # joined to a network, crossed out in red with Wi-Fi off. Click
        # it for Wi-Fi on/off, the network and the Wi-Fi settings
        widget.Wlan(
            format="{icon}",
            icons=[classic("modem")],
            disconnected_message=classic("modem").faded(0.4),
            off_message=classic("modem_off"),
            padding=5,
            popup=popup,
            decorations=[tray],
        ),
        # the battery: Windows 95's own tray icons by the charge (low,
        # with its red "!", below 10%; half below 50%; full); no
        # percentage. Click it for the charge, the power source and the
        # time left
        widget.Battery(
            format="{icon}",
            icons=[
                classic("battery_low"),
                classic("battery_half"),
                classic("battery_full"),
            ],
            thresholds=[0.1, 0.5],
            padding=5,
            popup=popup,
            decorations=[tray],
        ),
        # the speaker: a picture instead of text (muted: crossed out);
        # a click opens the volume menu
        widget.Volume(
            format="{icon}",
            icons=[classic("volume")],
            mute_message=classic("volume_muted"),
            padding=5,
            popup=popup,
            decorations=[tray],
        ),
        widget.Clock(format="%-I:%M %p", padding=6, decorations=[tray]),
    ]
    return bar.Bar(widgets, 40, background=grey)
