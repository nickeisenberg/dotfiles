"""Mac OS 9: Platinum's grey menu bar in Charcoal, the rainbow Apple and
its Apple menu, the app's menus, then the groups, the Control Strip's
Wi-Fi, battery and volume, the clock and the Application menu."""

import os

from macintile import bar, widget
from macintile.lazy import lazy
from macintile.popup import (
    AppleMenu,
    Applications,
    Folder,
    Item,
    RecentItems,
    Separator,
    Submenu,
)
from macintile.popupstyle import RetroStyle

# -- palette ------------------------------------------------------------------
# Platinum's face, its menus' selection (the screenshot's purple-blue),
# black text, and the grey of disabled lines and dividers
FACE, HIGHLIGHT, FG, DIM = "#dddddd", "#4349aa", "#000000", "#999999"
# Mac OS 8.5's Charcoal at 12 pixels: one square a point, sharp at 12
# (in ~/Library/Fonts, by scripts/os9/fetch-icons)
FONT = "Charcoal 12"
CONFIG = os.path.dirname(os.path.dirname(__file__))
# Mac OS 8/9's own pixel art: the bar's icons, and the menus' in menu/
# (fetched by scripts/os9/fetch-icons)
ICONS = os.path.join(CONFIG, "assets", "icons", "os9")
MENU_ICONS = os.path.join(ICONS, "menu")
SCRIPTS = os.path.join(CONFIG, "scripts")

# -- styles -------------------------------------------------------------------
POPUP = RetroStyle(
    theme="mac",
    font=FONT,
    fontsize=12,
    background=FACE,
    highlight=HIGHLIGHT,
    highlight_text="#ffffff",
    dim=DIM,
)


# -- helpers ------------------------------------------------------------------
def icon(name, size=16):
    """One of the bar's 16-pixel icons, kept sharp (pixel art): at 16
    points, two screen pixels a pixel on a Retina display, as Charcoal
    12's."""
    return widget.Picture(
        os.path.join(ICONS, name + ".png"), size=size, pixelated=True
    )


def pic(name):
    """A menu's icon, kept sharp (pixel art) at any size."""
    return widget.Picture(
        os.path.join(MENU_ICONS, name + ".png"), pixelated=True
    )


def settings(extension):
    """Open System Settings at a page, by its extension's id."""
    return lazy.spawn(f"open x-apple.systempreferences:{extension}")


def grip():
    """The Application menu's grip, Mac OS 9's: a white line, four raised
    dots and a grey line, the bar's height."""
    return widget.TextBox(icon("grip", size=20), padding=0)


# Spotlight: cmd+space, for Sherlock
SPOTLIGHT_CMD = (
    'osascript -e \'tell application "System Events" to '
    "keystroke space using command down'"
)

# Mac OS 9 icons for the apps and files the menus list; the rest keep
# their own
APP_ICONS = {
    "folder": pic("folder"),
    "Finder": pic("finder"),
    "Terminal": pic("terminal"),
    "Alacritty": pic("terminal"),
    "Ghostty": pic("terminal"),
    "Safari": pic("browser"),
    "Firefox": pic("browser"),
    "Google Chrome": pic("browser"),
    "Calculator": pic("calculator"),
    "TextEdit": pic("simpletext"),
    "Notes": pic("notepad"),
    "Stickies": pic("stickies"),
    "Preview": pic("pictureviewer"),
    "Photos": pic("scrapbook"),
    "Music": pic("cdplayer"),
    "Spotify": pic("cdplayer"),
    "System Settings": pic("controlpanels"),
    "System Information": pic("profiler"),
}
# the Application menu's: the same, 32 pixels in 16 points
FRONT_APP_ICONS = {
    name: widget.Picture(picture.path, size=16, pixelated=True)
    for name, picture in APP_ICONS.items()
    if name != "folder"
}
FILE_ICONS = {
    "folder": pic("folder"),
    ".txt": pic("textfile"),
    ".md": pic("textfile"),
    ".log": pic("textfile"),
    "*": pic("file"),
}


def control_panels():
    """Control Panels: System Settings' pages, by their Mac OS 9 names."""
    return [
        Item(
            "Appearance",
            settings("com.apple.Appearance-Settings.extension"),
            icon=pic("appearance"),
        ),
        Item(
            "Date & Time",
            settings("com.apple.Date-Time-Settings.extension"),
            icon=pic("datetime"),
        ),
        Item(
            "Energy Saver",
            lazy.open_settings("battery"),
            icon=pic("energysaver"),
        ),
        Item(
            "File Sharing",
            settings("com.apple.Sharing-Settings.extension"),
            icon=pic("filesharing"),
        ),
        Item("General Controls", lazy.open_settings(), icon=pic("general")),
        Item(
            "Keyboard",
            settings("com.apple.Keyboard-Settings.extension"),
            icon=pic("keyboard"),
        ),
        Item("Monitors", lazy.open_settings("displays"), icon=pic("monitors")),
        Item(
            "Mouse",
            settings("com.apple.Trackpad-Settings.extension"),
            icon=pic("mouse"),
        ),
        Item(
            "Network",
            settings("com.apple.Network-Settings.extension"),
            icon=pic("appletalk"),
        ),
        Item("Sound", lazy.open_settings("sound"), icon=pic("sound")),
    ]


def apple_menu():
    """The Apple menu, as Mac OS 9's: About This Computer, then its items
    in alphabetical order; after them the Mac's own (Sleep, Restart, ...)
    and Shut Down..."""
    return [
        Item(
            "About This Computer",
            settings("com.apple.SystemProfiler.AboutExtension"),
        ),
        Separator(),
        Item(
            "Apple System Profiler",
            lazy.spawn("open -a 'System Information'"),
            icon=pic("profiler"),
        ),
        Submenu(
            "Applications",
            Applications(icon=APP_ICONS),
            icon=pic("applications"),
        ),
        Item(
            "Calculator",
            lazy.spawn("open -a Calculator"),
            icon=pic("calculator"),
        ),
        Item(
            "Chooser",
            settings("com.apple.Print-Scan-Settings.extension"),
            icon=pic("chooser"),
        ),
        Submenu("Control Panels", control_panels(), icon=pic("controlpanels")),
        Submenu(
            "Favorites", Folder("~", icon=FILE_ICONS), icon=pic("favorites")
        ),
        Item("Note Pad", lazy.spawn("open -a Notes"), icon=pic("notepad")),
        Submenu(
            "Recent Applications",
            RecentItems("applications", icon=APP_ICONS),
            icon=pic("recentapps"),
        ),
        Submenu(
            "Recent Documents",
            RecentItems("documents", icon=FILE_ICONS),
            icon=pic("recentdocs"),
        ),
        Item(
            "Remote Access Status",
            lazy.open_settings("wifi"),
            icon=pic("remoteaccess"),
        ),
        Item("Scrapbook", lazy.spawn("open -a Photos"), icon=pic("scrapbook")),
        Item("Sherlock 2", lazy.spawn(SPOTLIGHT_CMD), icon=pic("sherlock")),
        Item("Stickies", lazy.spawn("open -a Stickies"), icon=pic("stickies")),
        Separator(),
        # the Mac's own: About This Mac, Sleep, Restart, Lock Screen, ...
        Submenu("Special", AppleMenu(), icon=pic("system")),
        Item(
            "Shut Down...",
            lazy.spawn(os.path.join(SCRIPTS, "powermenu", "powermenu-launch")),
            icon=pic("shutdown"),
        ),
    ]


# -- bar ----------------------------------------------------------------------
def make_bar(host):
    widgets = [
        # the rainbow Apple: one widget, its menu under it
        widget.Menu(
            [icon("apple")],
            entries=apple_menu(),
            padding=9,
            popup=POPUP,
        ),
        # the front app's menus: File, Edit, View, ...
        widget.AppMenu(popup=POPUP),
        widget.Spacer(),
        # the groups, the shown one selected as a menu title is, and the
        # layout
        widget.GroupBox(
            active=FG,
            inactive=DIM,
            highlight_method="block",
            this_current_screen_border=HIGHLIGHT,
            this_screen_border="#8f93c8",
            other_screen_border="#bbbbbb",
            block_highlight_text_color="#ffffff",
            spacing=2,
        ),
        widget.CurrentLayout(),
        # between them and the status icons: a grey line
        widget.Sep(foreground=DIM, size_percent=60, padding=6),
    ]
    # the Control Strip's modules, in the menu bar: work's VPN and
    # Cerberus (on the work machine), Wi-Fi, the battery and the volume
    if host.is_work:
        widgets += [
            # a padlock: faded while off; click it to connect
            widget.VPN(
                update_interval=5,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("GlobalProtect")
                },
                text=icon("vpn"),
                padding=5,
            ),
            # Cerberus: the app's own icon; click it for its menu
            widget.Image(
                app="Cerberus",
                size=16,
                padding=5,
                popup=POPUP,
                mouse_callbacks={
                    "Button1": lazy.open_menu_bar_item("Cerberus")
                },
            ),
        ]
    widgets += [
        # Wi-Fi: its fan, faded while not joined to a network, grey and
        # crossed out in red with Wi-Fi off. Click it for Wi-Fi on/off,
        # the network and the settings
        widget.Wlan(
            format="{icon}",
            icons=[icon("wifi")],
            disconnected_message=icon("wifi").faded(0.4),
            off_message=icon("wifi_off"),
            padding=4,
            popup=POPUP,
        ),
        # the battery: a gauge, blue to the charge (red below 10%, half
        # below 50%, full); click it for the charge, the power source and
        # the time left
        widget.Battery(
            format="{icon}",
            icons=[
                icon("battery_low"),
                icon("battery_half"),
                icon("battery_full"),
            ],
            thresholds=[0.1, 0.5],
            padding=4,
            popup=POPUP,
        ),
        # the Control Strip's speaker (muted: a red cross for its
        # waves); a click opens the volume menu
        widget.Volume(
            format="{icon}",
            icons=[icon("volume")],
            mute_message=icon("volume_muted"),
            padding=4,
            popup=POPUP,
        ),
        widget.Clock(format="%-I:%M %p", padding=9),
        # the Application menu: the front app's icon (Mac OS 9's, for the
        # apps it has one for) and name; a click opens the app's own menu
        # (About, Hide, Hide Others, Show All, Quit)
        grip(),
        widget.AppName(bold=False, icon=FRONT_APP_ICONS, popup=POPUP),
    ]
    return bar.Bar(widgets, 24, background=FACE)


# -- theme settings, read by config.py ----------------------------------------
widget_defaults = dict(font=FONT, fontsize=12, foreground=FG, padding=7)
# the Mac OS 9 desktop: the Finder face, embossed on periwinkle
wallpaper = "assets/wallpapers/retro-mac.png"
