"""Default macintile config.

Copy it to ~/.config/macintile/config.py (``macintile init-config``) and edit.
It is plain Python, like a qtile config.
"""

import os
import subprocess

from macintile import bar, widget
from macintile.config import Group, Key, Match, Screen, ScreenIndicator
from macintile.layout import Columns, Floating, MonadTall
from macintile.lazy import lazy
from macintile.widget import Text


def get_shell_output(cmd: str):
    return (
        subprocess.run(cmd, shell=True, check=False, stdout=subprocess.PIPE)
        .stdout.decode()
        .strip()
    )


HOSTNAME = get_shell_output("hostname")
is_work_maching = HOSTNAME in ["B347767"]

mod = "mod1"  # alt / option
sup = "mod4"  # cmd


def _find_app(name):
    for d in ("/Applications", os.path.expanduser("~/Applications")):
        path = os.path.join(d, f"{name}.app")
        if os.path.exists(path):
            return path
    return None


terminal = "open -a Terminal"
for _name in ("Alacritty", "Ghostty"):
    if _app := _find_app(_name):
        terminal = f"open -na '{_app}'"
        break

# A new browser window (in the current group), like qtile's `google-chrome`.
browser = "open -a Safari"
if _app := _find_app("Firefox"):
    browser = f"'{_app}/Contents/MacOS/firefox' --new-window"
elif _app := _find_app("Google Chrome"):
    browser = f"open -na '{_app}' --args --new-window google.com"

keys = [
    # focus
    Key(["control"], "h", lazy.layout.left(), desc="Focus left"),
    Key(["control"], "l", lazy.layout.right(), desc="Focus right"),
    Key(["control"], "j", lazy.layout.down(), desc="Focus down"),
    Key(["control"], "k", lazy.layout.up(), desc="Focus up"),
    # move
    Key([mod, "control"], "h", lazy.layout.shuffle_left(), desc="Move window left"),
    Key([mod, "control"], "l", lazy.layout.shuffle_right(), desc="Move window right"),
    Key([mod, "control"], "j", lazy.layout.shuffle_down(), desc="Move window down"),
    Key([mod, "control"], "k", lazy.layout.shuffle_up(), desc="Move window up"),
    # resize
    Key([mod, "shift"], "h", lazy.layout.grow_left(), desc="Grow window left"),
    Key([mod, "shift"], "l", lazy.layout.grow_right(), desc="Grow window right"),
    Key([mod, "shift"], "j", lazy.layout.grow_down(), desc="Grow window down"),
    Key([mod, "shift"], "k", lazy.layout.grow_up(), desc="Grow window up"),
    Key([mod], "n", lazy.layout.normalize(), desc="Reset all window sizes"),
    Key([mod], "s", lazy.layout.toggle_split(), desc="Toggle column split/stack"),
    # window
    Key([mod], "f", lazy.window.toggle_fullscreen(), desc="Toggle fullscreen"),
    Key([mod], "t", lazy.window.toggle_floating(), desc="Toggle floating"),
    Key([mod], "q", lazy.window.kill(), desc="Close window"),
    # misc
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "b", lazy.spawn(browser), desc="Launch browser"),
    Key(
        [mod, "control"],
        "b",
        lazy.toggle_menu_bar(),
        desc="Hide the bar to reach the macOS menu bar, or show it",
    ),
    Key([mod], "Tab", lazy.next_layout(), desc="Next layout"),
    Key([mod, "control"], "r", lazy.reload_config(), desc="Reload config"),
    Key([mod, "shift"], "q", lazy.shutdown(), desc="Quit macintile"),
    Key(
        [mod, "control"],
        "q",
        lazy.spawn(os.path.expanduser("~/.config/macintile/scripts/powermenu-launch")),
        desc="Power menu",
    ),
    Key(
        [mod, "control"],
        "a",
        lazy.spawn(
            os.path.expanduser("~/.config/macintile/scripts/app-launcher-launch")
        ),
        desc="App launcher",
    ),
]

# Groups 1-6 live on the primary display, 7-0 on the second one.
# With a single display every group uses it.
groups = [Group(str(i), screen_affinity=0) for i in range(1, 7)] + [
    Group("7", screen_affinity=1),
    Group("8", screen_affinity=1),
    Group("9", screen_affinity=1),
    Group("0", label="10", screen_affinity=1),
]

if is_work_maching:
    groups[0].matches = [Match(app="Microsoft Outlook")]
    groups[1].matches = [Match(app="Microsoft Teams")]

for g in groups:
    keys += [
        Key(
            [mod], g.name, lazy.group[g.name].toscreen(), desc=f"Go to group {g.label}"
        ),
        Key(
            [mod, "control"],
            g.name,
            lazy.window.togroup(g.name, switch_group=True),
            desc=f"Move window to group {g.label}",
        ),
    ]

# Focused-window border, vague blue like the tmux active pane. No
# border_radius: each window's own corner radius is used.
border_focus = "#7e98e8"
border_width = 2
margin = 2

layouts = [
    Columns(margin=margin, border_width=border_width, border_focus=border_focus),
    MonadTall(
        margin=margin,
        ratio=0.6,
        border_width=border_width,
        border_focus=border_focus,
    ),
    # Also the border of floating windows (float_rules), e.g. the power menu.
    Floating(border_width=border_width, border_focus=border_focus),
]

# Windows matching any of these start floating.
float_rules = [
    Match(app="System Settings"),
    Match(app="Calculator"),
    Match(app="Archive Utility"),
    Match(title="powermenu", center=True),
    Match(title="applauncher", center=True),
]

# The groups and layout in the menu bar: `1 (2) 3 4 5 6  columns`.
# None leaves it out of the menu bar.
screen_indicator = ScreenIndicator(
    current="({})",  # the group on the screen
    focused="[{}]",  # the group on the screen that has focus
    other="{}",  # the other groups
    separator=" ",  # between groups
    hide_empty=False,  # leave out groups with no windows
    show_layout=True,
    layout_format="  {}",
    active="#1f1f28",  # groups with windows
    inactive="#9a9aa8",  # empty groups
    layout_color="#5a6fbf",  # the layout name
    focused_color="#c25670",  # the focused screen's group; None: as the others
)

# A bar like qtile's on each display. With the menu bar set to hide
# (System Settings > Control Center > "Automatically hide and show the
# menu bar": Always) it takes the menu bar's place; on the laptop it
# fills the strip beside the camera notch, the widgets after the Spacer
# going right of the notch.
bar_bg = "#1f1f28"
green = "#7ec27e"
red = "#c25670"


def vpn():
    """VPN in green when connected, red when not. Connected: a tunnel
    interface (utunN) has an IPv4 address, which the VPN gives it; the
    system's own tunnels have only IPv6. Runs in a thread every 5s."""
    out = get_shell_output("ifconfig")
    tunnel = False
    for line in out.splitlines():
        if not line.startswith(("\t", " ")):
            tunnel = line.startswith("utun")
        elif tunnel and line.strip().startswith("inet "):
            return Text("VPN", color=green)
    return Text("VPN", color=red)


widget_defaults = dict(
    fontsize=13,
    foreground="#c8c8d0",
    padding=6,
)


def make_bar():
    widgets = [
        widget.AppleLogo(fontsize=15),  # a click opens the Apple menu
        widget.GroupBox(
            active="#dcdce4",  # groups with windows
            inactive="#6c6c7a",  # empty groups
            highlight_method="block",
            this_current_screen_border="#c25670",  # shown, screen focused
            this_screen_border="#5a6fbf",  # shown, other screen focused
            other_screen_border="#3a3a48",
            block_highlight_text_color="#ffffff",
            spacing=5,
        ),
        widget.CurrentLayout(foreground="#7e98e8"),
        widget.WindowName(fmt="{app}: {name}"),
        widget.Spacer(),
    ]
    right = []
    if is_work_maching:
        # menu-bar-only apps: a click opens their menu under the widget
        right += [
            widget.GenPollText(
                vpn,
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
    # a white line between each of the right-side widgets
    for i, w in enumerate(right):
        if i:
            widgets.append(widget.Sep(foreground="#ffffff", size_percent=60, padding=4))
        widgets.append(w)
    return bar.Bar(widgets, 26, background=bar_bg)


# screens[0] is the main display, then the others left to right.
screens = [Screen(top=make_bar()), Screen(top=make_bar())]
