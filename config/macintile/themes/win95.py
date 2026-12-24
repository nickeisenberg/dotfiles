"""Windows 95: a grey taskbar, a flag Start button, quick-launch icons,
the groups, and a sunken tray with the volume and the clock."""

import os

from macintile import bar, widget
from macintile.decoration import Border, Pill
from macintile.lazy import lazy
from macintile.popup import (
    AppleMenu,
    Applications,
    Folder,
    Item,
    RecentFiles,
    Separator,
    Submenu,
)
from macintile.popupstyle import RetroStyle

# -- palette ------------------------------------------------------------------
GREY, SHADOW, FG = "#c0c0c0", "#808080", "#000000"
# MS Sans Serif, Windows 95's own UI font (its TrueType version ships with
# macOS; regular only, so bold text shows regular)
FONT = "Microsoft Sans Serif"
CONFIG = os.path.dirname(os.path.dirname(__file__))
# the original Windows icons, as <name>.png; the Start menu's in menu/
# (fetched by scripts/win95/fetch-icons)
ICONS = os.path.join(CONFIG, "assets", "icons", "win95")
MENU_ICONS = os.path.join(ICONS, "menu")
SCRIPTS = os.path.join(CONFIG, "scripts")

# -- styles -------------------------------------------------------------------
POPUP = RetroStyle(theme="win95", font=FONT, fontsize=12)
# the Start menu: large icons, small ones in its submenus
START = POPUP.replace(icon_size=(32, 16))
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


def pic(name):
    """A Start menu icon, kept sharp (pixel art) at any size."""
    return widget.Picture(
        os.path.join(MENU_ICONS, name + ".png"), pixelated=True
    )


# Windows icons for the apps and files the Start menu lists; the rest
# keep their own
APP_ICONS = {
    "folder": pic("folder"),
    "Terminal": pic("msdos"),
    "Alacritty": pic("msdos"),
    "Ghostty": pic("msdos"),
    "Finder": pic("explorer"),
    "Calculator": pic("calculator"),
    "TextEdit": pic("notepad"),
    "Notes": pic("notepad"),
    "Preview": pic("paint"),
    "Music": pic("cdplayer"),
    "Spotify": pic("cdplayer"),
    "Safari": pic("internet"),
    "Firefox": pic("internet"),
    "Google Chrome": pic("internet"),
    "System Settings": pic("controlpanel"),
    "App Store": pic("appwiz"),
}
FILE_ICONS = {
    "folder": pic("folder"),
    ".txt": pic("textfile"),
    ".md": pic("textfile"),
    ".log": pic("textfile"),
    "*": pic("file"),
}


def start_menu(host):
    """The Start menu: Programs, Documents, Settings, Find, Help, Run...,
    Shut Down..."""
    return [
        Submenu(
            "Programs", Applications(icon=APP_ICONS), icon=pic("programs")
        ),
        Submenu(
            "Documents", RecentFiles(icon=FILE_ICONS), icon=pic("documents")
        ),
        Submenu(
            "Settings",
            [
                Item(
                    "Control Panel",
                    lazy.open_settings(),
                    icon=pic("controlpanel"),
                ),
                Item(
                    "Network", lazy.open_settings("wifi"), icon=pic("network")
                ),
                Item("Sound", lazy.open_settings("sound"), icon=pic("sound")),
                Item(
                    "Display",
                    lazy.open_settings("displays"),
                    icon=pic("display"),
                ),
                Item(
                    "Power", lazy.open_settings("battery"), icon=pic("battery")
                ),
                Separator(),
                # the Mac's own: About This Mac, Sleep, Restart, ...
                Submenu("Apple Menu", AppleMenu(), icon=pic("computer")),
            ],
            icon=pic("settings"),
        ),
        Submenu(
            "Find",
            [
                Submenu(
                    "Files or Folders",
                    Folder("~", icon=FILE_ICONS),
                    icon=pic("folder"),
                ),
                Item(
                    "On the Internet...",
                    lazy.spawn(host.browser),
                    icon=pic("internet"),
                ),
            ],
            icon=pic("find"),
        ),
        Item(
            "Help",
            lazy.spawn(
                "open https://github.com/nickeisenberg/macintile#readme"
            ),
            icon=pic("help"),
        ),
        Item(
            "Run...",
            lazy.spawn(
                os.path.join(SCRIPTS, "launcher", "app-launcher-launch")
            ),
            icon=pic("run"),
        ),
        Separator(),
        Item(
            "Shut Down...",
            lazy.spawn(os.path.join(SCRIPTS, "powermenu", "powermenu-launch")),
            icon=pic("shutdown"),
        ),
    ]


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        # Start: the flag and the label, one widget, so the Start menu
        # opens over the whole button
        widget.Menu(
            [icon("start"), " Start"],
            entries=start_menu(host),
            padding=5,
            popup=START,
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
