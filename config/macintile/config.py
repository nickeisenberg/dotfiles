"""Default macintile config.

Copy it to ~/.config/macintile/config.py (``macintile init-config``) and edit.
It is plain Python, like a qtile config.
"""

import os
import runpy
import subprocess

from macintile.config import Group, Key, Match, Screen, ScreenIndicator
from macintile.layout import Columns, Floating, MonadTall
from macintile.lazy import lazy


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

# The bar's look comes from a rice in rices/ (see rices/README.md): the one
# named in ~/.local/state/macintile/rice, or $MACINTILE_RICE; mod+control+t
# moves to the next one. On the laptop the bar fills the strip beside the
# camera notch, the widgets after the Spacer going right of the notch.
RICES = ["native", "floating", "pills", "powerline", "minimal", "retro", "win95"]
RICE_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)), "rices")
# the choice is state, not config: kept out of the dotfiles repo
RICE_FILE = os.path.expanduser("~/.local/state/macintile/rice")


def current_rice():
    name = os.environ.get("MACINTILE_RICE")
    if name is None and os.path.exists(RICE_FILE):
        with open(RICE_FILE) as f:
            name = f.read().strip()
    return name if name in RICES else RICES[0]


def next_rice(wm):
    name = RICES[(RICES.index(current_rice()) + 1) % len(RICES)]
    os.makedirs(os.path.dirname(RICE_FILE), exist_ok=True)
    with open(RICE_FILE, "w") as f:
        f.write(name + "\n")
    lazy.reload_config()(wm)


# run fresh on every reload (an import would be cached)
rice = runpy.run_path(os.path.join(RICE_DIR, current_rice() + ".py"))
widget_defaults = rice["widget_defaults"]
BAR_POSITION = rice.get("position", "top")  # "top" or "bottom"
# the rice's wallpaper (a file in assets/), set with it
ASSETS = os.path.join(os.path.dirname(os.path.realpath(__file__)), "assets")
WALLPAPER = os.path.join(ASSETS, rice.get("wallpaper", "house-on-river.jpg"))


def make_bar():
    return rice["make_bar"](is_work_maching)


keys.append(Key([mod, "control"], "t", next_rice, desc="Next bar rice"))

# screens[0] is the main display, then the others left to right.
screens = [
    Screen(**{BAR_POSITION: make_bar()}, wallpaper=WALLPAPER),
    Screen(**{BAR_POSITION: make_bar()}, wallpaper=WALLPAPER),
]
