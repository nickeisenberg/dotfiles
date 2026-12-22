"""macintile config. Plain Python, like a qtile config.

Sections: environment, theme, keys, groups, layouts, rules,
screen indicator, screens. The bar's look comes from a theme in themes/
(see themes/README.md).
"""

import os
import runpy
import socket
from types import SimpleNamespace

from macintile.config import Group, Key, Match, Screen, ScreenIndicator
from macintile.core.manager import WindowManager
from macintile.layout import Columns, Floating, MonadTall
from macintile.lazy import lazy

CONFIG_DIR = os.path.dirname(os.path.realpath(__file__))
SCRIPTS = os.path.join(CONFIG_DIR, "scripts")

mod = "mod1"  # alt / option
sup = "mod4"  # cmd

click_desktop_on_empty_group = True


# -- environment --------------------------------------------------------------
def first_app(*names):
    """The path of the first of ``names`` (.app) that is installed."""
    for name in names:
        for d in ("/Applications", os.path.expanduser("~/Applications")):
            if os.path.exists(path := os.path.join(d, f"{name}.app")):
                return name, path
    return None, None


def terminal_cmd():
    _, app = first_app("Alacritty", "Ghostty")
    return f"open -na '{app}'" if app else "open -a Terminal"


def browser_cmd():
    """A new browser window (in the current group)."""
    name, app = first_app("Firefox", "Google Chrome")
    if name == "Firefox":
        return f"'{app}/Contents/MacOS/firefox' --new-window"
    if name == "Google Chrome":
        return f"open -na '{app}' --args --new-window google.com"
    return "open -a Safari"


# passed to the theme's make_bar
host = SimpleNamespace(
    is_work=socket.gethostname().split(".")[0] in {"B347767"},
    terminal=terminal_cmd(),
    browser=browser_cmd(),
)

# -- theme --------------------------------------------------------------------
# A file in themes/ (see themes/README.md). The choice is state, not config:
# $MACINTILE_THEME, else the name in THEME_FILE, else the first in THEMES.
THEMES = [
    "simple",
    "floating",
    "pills",
    "powerline",
    "minimal",
    "retro",
    "win95",
    "os9",
]
THEME_FILE = os.path.expanduser("~/.local/state/macintile/theme")


def current_theme():
    name = os.environ.get("MACINTILE_THEME")
    if name is None and os.path.exists(THEME_FILE):
        with open(THEME_FILE) as f:
            name = f.read().strip()
    return name if name in THEMES else THEMES[0]


def next_theme(wm: WindowManager):
    name = THEMES[(THEMES.index(current_theme()) + 1) % len(THEMES)]
    os.makedirs(os.path.dirname(THEME_FILE), exist_ok=True)
    with open(THEME_FILE, "w") as f:
        f.write(name + "\n")
    wm.reload_config()


# run_path, not import: a fresh run on every reload
theme = runpy.run_path(
    os.path.join(CONFIG_DIR, "themes", current_theme() + ".py")
)
widget_defaults = theme["widget_defaults"]

# -- keys ---------------------------------------------------------------------
keys = [
    # focus
    Key(["control"], "h", lazy.layout.left(), desc="Focus left"),
    Key(["control"], "l", lazy.layout.right(), desc="Focus right"),
    Key(["control"], "j", lazy.layout.down(), desc="Focus down"),
    Key(["control"], "k", lazy.layout.up(), desc="Focus up"),
    # move
    Key(
        [mod, "control"],
        "h",
        lazy.layout.shuffle_left(),
        desc="Move window left",
    ),
    Key(
        [mod, "control"],
        "l",
        lazy.layout.shuffle_right(),
        desc="Move window right",
    ),
    Key(
        [mod, "control"],
        "j",
        lazy.layout.shuffle_down(),
        desc="Move window down",
    ),
    Key(
        [mod, "control"], "k", lazy.layout.shuffle_up(), desc="Move window up"
    ),
    # resize
    Key([mod, "shift"], "h", lazy.layout.grow_left(), desc="Grow window left"),
    Key(
        [mod, "shift"], "l", lazy.layout.grow_right(), desc="Grow window right"
    ),
    Key([mod, "shift"], "j", lazy.layout.grow_down(), desc="Grow window down"),
    Key([mod, "shift"], "k", lazy.layout.grow_up(), desc="Grow window up"),
    Key([mod], "n", lazy.layout.normalize(), desc="Reset all window sizes"),
    Key(
        [mod],
        "s",
        lazy.layout.toggle_split(),
        desc="Toggle column split/stack",
    ),
    # window
    Key([mod], "f", lazy.window.toggle_fullscreen(), desc="Toggle fullscreen"),
    Key([mod], "t", lazy.window.toggle_floating(), desc="Toggle floating"),
    Key([mod], "q", lazy.window.kill(), desc="Close window"),
    # apps
    Key([mod], "Return", lazy.spawn(host.terminal), desc="Launch terminal"),
    Key([mod], "b", lazy.spawn(host.browser), desc="Launch browser"),
    Key(
        [mod, "control"],
        "a",
        lazy.spawn(os.path.join(SCRIPTS, "launcher", "app-launcher-launch")),
        desc="App launcher",
    ),
    # bar and layouts
    Key(
        [mod, "control"],
        "b",
        lazy.toggle_menu_bar(),
        desc="Hide the bar to reach the macOS menu bar, or show it",
    ),
    Key([mod], "Tab", lazy.next_layout(), desc="Next layout"),
    Key([mod, "control"], "t", next_theme, desc="Next bar theme"),
    # macintile
    Key([mod, "control"], "r", lazy.restart(), desc="Restart macintile"),
    Key([mod, "shift"], "q", lazy.shutdown(), desc="Quit macintile"),
    Key(
        [mod, "control"],
        "q",
        lazy.spawn(os.path.join(SCRIPTS, "powermenu", "powermenu-launch")),
        desc="Power menu",
    ),
]

# -- groups -------------------------------------------------------------------
# Groups 1-6 live on the primary display, 7-0 on the second one.
# With a single display every group uses it.
groups = [Group(str(i), screen_affinity=0) for i in range(1, 7)] + [
    Group("7", screen_affinity=1),
    Group("8", screen_affinity=1),
    Group("9", screen_affinity=1),
    Group("0", label="10", screen_affinity=1),
]

if host.is_work:
    groups[0].matches = [Match(app="Microsoft Outlook")]
    groups[1].matches = [Match(app="Microsoft Teams")]

for g in groups:
    keys += [
        Key(
            [mod],
            g.name,
            lazy.group[g.name].toscreen(),
            desc=f"Go to group {g.label}",
        ),
        Key(
            [mod, "control"],
            g.name,
            lazy.window.togroup(g.name, switch_group=True),
            desc=f"Move window to group {g.label}",
        ),
    ]

# -- layouts ------------------------------------------------------------------
# No border_radius: each window's own corner radius is used.
border = dict(border_width=2, border_focus="#7e98e8")
margin = 2

layouts = [
    Columns(margin=margin, **border),
    MonadTall(margin=margin, ratio=0.6, **border),
    # also the border of floating windows (float_rules), e.g. the power menu
    Floating(**border),
]

# -- rules --------------------------------------------------------------------
# Windows matching any of these start floating.
float_rules = [
    Match(app="System Settings"),
    Match(app="Calculator"),
    Match(app="Archive Utility"),
    Match(title="powermenu", center=True),
    Match(title="applauncher", center=True),
]

# -- screen indicator ---------------------------------------------------------
# The groups and layout in the macOS menu bar: `1 (2) 3 4 5 6  columns`.
# Its colours suit the menu bar, not the theme. None leaves it out.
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

# -- screens ------------------------------------------------------------------
# screens[0] is the main display, then the others left to right. On the
# laptop the bar fills the strip beside the camera notch, the widgets after
# the Spacer going right of the notch.
position = theme.get("position", "top")  # or "bottom"
wallpaper = theme.get("wallpaper", "assets/wallpapers/house-on-river.jpg")
screens = [
    Screen(**{position: theme["make_bar"](host)}, wallpaper=wallpaper)
    for _ in range(2)
]
