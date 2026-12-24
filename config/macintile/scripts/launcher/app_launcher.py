#!/usr/bin/env python3
"""A rofi-like app launcher with app icons.

Icons are drawn as real images in terminals with an image protocol
(kitty graphics / sixel, e.g. Ghostty, kitty, WezTerm) and as
colored half blocks everywhere else (e.g. Alacritty). The half-block
renderer keeps the icon's transparency, so icons keep their shape on
any background instead of sitting on black squares.

    app_launcher.py [--icons auto|graphics|blocks]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image as PILImage
from rich.color import Color
from rich.console import Console, ConsoleOptions, RenderResult
from rich.segment import Segment
from rich.style import Style
from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, VerticalScroll
from textual.widget import Widget
from textual.widgets import Input, Label, Static

# Must be imported before the app starts: it asks the terminal what
# image protocol it speaks, which is impossible once Textual runs.
from textual_image import renderable as _image_renderable
from textual_image.widget import Image as GraphicsImage

APP_DIRS = (
    Path("/Applications"),
    Path("/System/Applications"),
    Path.home() / "Applications",
)
EXTRA_APPS = (Path("/System/Library/CoreServices/Finder.app"),)

CACHE_DIR = Path.home() / ".cache" / "macintile"
ICON_DIR = CACHE_DIR / "app-icons"
HISTORY_FILE = CACHE_DIR / "app-launcher-history.json"
ICON_PX = 256  # cached icon size; plenty for crisp terminal images

TILE_W = 16  # tile width in cells
ICON_W, ICON_H = 10, 5  # icon size in cells (10x10 "pixels" as half blocks)


def terminal_has_graphics() -> bool:
    renderer = _image_renderable.Image
    if renderer in (
        _image_renderable.HalfcellImage,
        _image_renderable.UnicodeImage,
    ):
        return False
    if renderer is _image_renderable.SixelImage and os.environ.get("TMUX"):
        # tmux answers the sixel query itself, then shows "SIXEL IMAGE"
        # placeholders when the real terminal (e.g. Alacritty) can't draw
        # sixel. Trust it only if tmux says that terminal has sixel.
        try:
            features = subprocess.run(
                ("tmux", "display-message", "-p", "#{client_termfeatures}"),
                capture_output=True,
                text=True,
                timeout=2,
            ).stdout
        except (OSError, subprocess.SubprocessError):
            return False
        return "sixel" in features.strip().split(",")
    return True


# --------------------------------------------------------------------- apps


@dataclass(frozen=True)
class AppEntry:
    name: str
    path: str

    @property
    def icon_file(self) -> Path:
        # Keyed on Info.plist's mtime, so an app update refreshes its icon.
        plist = Path(self.path, "Contents", "Info.plist")
        try:
            stamp = (
                (plist if plist.exists() else Path(self.path))
                .stat()
                .st_mtime_ns
            )
        except OSError:
            stamp = 0
        key = hashlib.sha1(f"{self.path}:{stamp}".encode()).hexdigest()[:20]
        return ICON_DIR / f"{key}.png"


def find_apps() -> list[AppEntry]:
    """.app bundles in APP_DIRS and one folder below (Utilities, vendor
    folders); the first app of a name wins."""
    found: dict[str, AppEntry] = {}

    def add(path: Path) -> None:
        name = path.stem
        if name not in found:
            found[name] = AppEntry(name, str(path))

    for root in APP_DIRS:
        try:
            children = sorted(root.iterdir())
        except OSError:
            continue
        for child in children:
            if child.suffix == ".app":
                add(child)
            elif child.is_dir() and not child.name.startswith("."):
                try:
                    for sub in sorted(child.iterdir()):
                        if sub.suffix == ".app":
                            add(sub)
                except OSError:
                    pass
    for path in EXTRA_APPS:
        if path.exists():
            add(path)
    return list(found.values())


# The icon Finder shows, via NSWorkspace, from JavaScript for Automation:
# works for .icns and Assets.car icons alike, with no extra Python deps.
_ICON_JXA = """
ObjC.import('AppKit');
function run(argv) {
  const size = parseInt(argv[0]);
  const ws = $.NSWorkspace.sharedWorkspace;
  for (let i = 1; i + 1 < argv.length; i += 2) {
    const icon = ws.iconForFile(argv[i]);
    const rep = $.NSBitmapImageRep.alloc
      .initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
        null, size, size, 8, 4, true, false, $.NSDeviceRGBColorSpace, 0, 0);
    $.NSGraphicsContext.saveGraphicsState;
    $.NSGraphicsContext.setCurrentContext(
      $.NSGraphicsContext.graphicsContextWithBitmapImageRep(rep));
    icon.drawInRectFromRectOperationFraction(
      $.NSMakeRect(0, 0, size, size), $.NSZeroRect,
      $.NSCompositingOperationCopy, 1.0);
    $.NSGraphicsContext.restoreGraphicsState;
    rep.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $())
      .writeToFileAtomically(argv[i + 1], true);
  }
}
"""


def extract_icons(apps: list[AppEntry]) -> None:
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    args: list[str] = []
    for app in apps:
        args += [app.path, str(app.icon_file)]
    subprocess.run(
        (
            "osascript",
            "-l",
            "JavaScript",
            "-e",
            _ICON_JXA,
            str(ICON_PX),
            *args,
        ),
        capture_output=True,
        timeout=60,
    )


def load_history() -> dict[str, int]:
    try:
        return {
            str(k): int(v)
            for k, v in json.loads(HISTORY_FILE.read_text()).items()
        }
    except (OSError, ValueError, AttributeError):
        return {}


def save_history(history: dict[str, int]) -> None:
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        HISTORY_FILE.write_text(json.dumps(history, indent=1, sort_keys=True))
    except OSError:
        pass


def match_rank(query: str, name: str) -> int | None:
    """Lower is better; None: no match. Prefix, then word start, then
    substring, then the query's letters in order (e.g. "vsc")."""
    if not query:
        return 0
    q, n = query.lower(), name.lower()
    if n.startswith(q):
        return 0
    words = n.replace("-", " ").replace("_", " ").split()
    if any(w.startswith(q) for w in words):
        return 1
    if q in n:
        return 2
    it = iter(n)
    if all(c in it for c in q):
        return 3
    return None


# -------------------------------------------------------------------- icons


class HalfBlocks:
    """Rich renderable: an RGBA image as half blocks, two pixels per cell.
    Transparent pixels are left blank, so the background shows through."""

    def __init__(self, image: PILImage.Image, width: int, height: int) -> None:
        # Premultiplied resize: no dark fringes around transparent edges.
        self.pixels = (
            image.convert("RGBa")
            .resize((width, height * 2), PILImage.Resampling.LANCZOS)
            .convert("RGBA")
            .load()
        )
        self.width, self.height = width, height

    def __rich_console__(
        self, console: Console, options: ConsoleOptions
    ) -> RenderResult:
        px = self.pixels
        styles: dict[tuple, Style] = {}

        def style(fg, bg) -> Style:
            key = (fg, bg)
            if key not in styles:
                styles[key] = Style(
                    color=Color.from_rgb(*fg) if fg else None,
                    bgcolor=Color.from_rgb(*bg) if bg else None,
                )
            return styles[key]

        for y in range(self.height):
            for x in range(self.width):
                top, bottom = px[x, 2 * y], px[x, 2 * y + 1]
                t = top[:3] if top[3] >= 128 else None
                b = bottom[:3] if bottom[3] >= 128 else None
                if t and b:
                    yield Segment("▀", style(t, b))
                elif t:
                    yield Segment("▀", style(t, None))
                elif b:
                    yield Segment("▄", style(b, None))
                else:
                    yield Segment(" ")
            yield Segment.line()


class BlockIcon(Widget):
    """An icon as half blocks; until the icon is extracted, the app's
    initial."""

    DEFAULT_CSS = """
    BlockIcon { width: 10; height: 5; content-align: center middle; }
    BlockIcon.-placeholder { color: ansi_bright_black; text-style: bold; }
    """

    def __init__(self, app_entry: AppEntry, path: Path | None) -> None:
        super().__init__()
        self.app_entry = app_entry
        self._path = path
        self._image: PILImage.Image | None = None
        self._cache: tuple[tuple[int, int], HalfBlocks] | None = None
        self.set_class(path is None, "-placeholder")

    def set_icon(self, path: Path) -> None:
        self._path, self._image, self._cache = path, None, None
        self.remove_class("-placeholder")
        self.refresh()

    def render(self):
        if self._path is not None and self._image is None:
            try:
                self._image = PILImage.open(self._path).convert("RGBA")
            except OSError:
                self._path = None
                self.add_class("-placeholder")
        if self._image is None:
            return self.app_entry.name[:1].upper()
        size = (self.content_size.width, self.content_size.height)
        if self._cache is None or self._cache[0] != size:
            self._cache = (size, HalfBlocks(self._image, *size))
        return self._cache[1]


class GraphicsIcon(Widget):
    """An icon as a real image (kitty graphics / sixel)."""

    DEFAULT_CSS = """
    GraphicsIcon { width: 10; height: 5; }
    GraphicsIcon > * { width: 10; height: 5; }
    GraphicsIcon > Static {
        content-align: center middle;
        color: ansi_bright_black;
        text-style: bold;
    }
    """

    def __init__(self, app_entry: AppEntry, path: Path | None) -> None:
        super().__init__()
        self.app_entry = app_entry
        self._path = path

    def compose(self) -> ComposeResult:
        if self._path is None:
            yield Static(self.app_entry.name[:1].upper())
        else:
            yield GraphicsImage(self._path)

    def set_icon(self, path: Path) -> None:
        self._path = path
        self.remove_children()
        self.mount(GraphicsImage(path))


# --------------------------------------------------------------------- app


class Tile(Vertical):
    def __init__(self, app_entry: AppEntry, icon: Widget) -> None:
        super().__init__()
        self.app_entry = app_entry
        self.icon = icon

    def compose(self) -> ComposeResult:
        yield self.icon
        name = self.app_entry.name
        if len(name) > TILE_W - 2:
            name = name[: TILE_W - 3] + "…"
        yield Label(name, classes="name")


class AppGrid(VerticalScroll, can_focus=False):
    def on_resize(self, event) -> None:
        self.app.update_columns(event.size.width)


class AppLauncher(App[AppEntry | None]):
    CSS = f"""
    Screen {{
        background: ansi_black;
        overflow: hidden;
    }}

    #panel {{
        padding: 1 2;
        background: ansi_black;
    }}

    #search {{
        height: 1;
        width: 100%;
        border: none;
        padding: 0;
        background: transparent;
        color: ansi_white;
    }}

    #search:focus {{
        border: none;
        background-tint: transparent;
    }}

    .separator {{
        height: 1;
        color: ansi_bright_black;
        margin-top: 1;
    }}

    #grid {{
        layout: grid;
        grid-size: 5;
        grid-columns: {TILE_W};
        grid-rows: 7;
        height: 1fr;
        margin-top: 1;
        background: transparent;
        scrollbar-size-vertical: 1;
        scrollbar-background: ansi_black;
        scrollbar-color: ansi_bright_black;
        scrollbar-color-hover: ansi_bright_black;
        scrollbar-color-active: ansi_bright_black;
    }}

    Tile {{
        width: {TILE_W};
        height: 7;
        padding-top: 1;
        align-horizontal: center;
        background: transparent;
    }}

    Tile .name {{
        width: 100%;
        text-align: center;
        color: ansi_white;
    }}

    Tile.-selected {{
        background: ansi_blue;
    }}

    Tile.-selected .name {{
        color: ansi_black;
        text-style: bold;
    }}

    #empty {{
        display: none;
        color: ansi_bright_black;
        margin-top: 1;
    }}

    #footer {{
        height: 1;
        color: ansi_bright_black;
    }}
    """

    BINDINGS = [
        Binding("escape", "quit", show=False, priority=True),
        Binding("enter", "launch", show=False, priority=True),
        Binding("left", "move(-1, 0)", show=False, priority=True),
        Binding("right", "move(1, 0)", show=False, priority=True),
        Binding("up", "move(0, -1)", show=False, priority=True),
        Binding("down", "move(0, 1)", show=False, priority=True),
        # Emacs-style: n/p next/previous row, f/b forward/back.
        Binding("ctrl+p", "move(0, -1)", show=False, priority=True),
        Binding("ctrl+n", "move(0, 1)", show=False, priority=True),
        Binding("ctrl+b", "move(-1, 0)", show=False, priority=True),
        Binding("ctrl+f", "move(1, 0)", show=False, priority=True),
        Binding("shift+tab", "move(-1, 0)", show=False, priority=True),
        Binding("tab", "move(1, 0)", show=False, priority=True),
    ]

    def __init__(self, graphics: bool) -> None:
        super().__init__(ansi_color=True)
        self.graphics = graphics
        self.history = load_history()
        self.apps = find_apps()
        icon_cls = GraphicsIcon if graphics else BlockIcon
        self.tiles: dict[str, Tile] = {}
        self.missing: list[AppEntry] = []
        for app in self.apps:
            icon_file = app.icon_file
            have = icon_file.exists()
            if not have:
                self.missing.append(app)
            self.tiles[app.path] = Tile(
                app, icon_cls(app, icon_file if have else None)
            )
        self.shown: list[Tile] = []
        self.cursor = 0
        self.grid_columns = 5

    def compose(self) -> ComposeResult:
        with Vertical(id="panel"):
            yield Input(placeholder="Search apps…", id="search")
            yield Static("─" * 200, classes="separator")
            with AppGrid(id="grid"):
                yield from self.tiles.values()
            yield Static("No matching apps", id="empty")
            yield Static("─" * 200, classes="separator")
            yield Static("", id="footer")

    def on_mount(self) -> None:
        self.query_one(Input).focus()
        self.apply_filter("")
        if self.missing:
            self.load_icons(self.missing)
        self.prune_icon_cache()

    def update_columns(self, width: int) -> None:
        columns = max(1, (width - 1) // TILE_W)  # minus the scrollbar
        if columns != self.grid_columns:
            self.grid_columns = columns
            self.query_one(AppGrid).styles.grid_size_columns = columns

    # ------------------------------------------------------------ filtering

    def on_input_changed(self, event: Input.Changed) -> None:
        self.apply_filter(event.value.strip())

    def apply_filter(self, query: str) -> None:
        ranked = []
        for app in self.apps:
            rank = match_rank(query, app.name)
            if rank is not None:
                uses = self.history.get(app.path, 0)
                ranked.append(((rank, -uses, app.name.lower()), app.path))
        ranked.sort()
        order = {path: i for i, (_, path) in enumerate(ranked)}

        for path, tile in self.tiles.items():
            tile.display = path in order
        grid = self.query_one("#grid")
        grid.sort_children(
            key=lambda t: order.get(t.app_entry.path, len(order))
        )
        self.shown = [self.tiles[path] for _, path in ranked]
        self.query_one("#empty").display = not self.shown
        self.select(0)
        grid.scroll_home(animate=False)

    # ----------------------------------------------------------- selection

    def select(self, index: int) -> None:
        for tile in self.query("Tile.-selected"):
            tile.remove_class("-selected")
        if not self.shown:
            self.cursor = 0
            self.update_footer()
            return
        self.cursor = max(0, min(index, len(self.shown) - 1))
        tile = self.shown[self.cursor]
        tile.add_class("-selected")
        self.query_one("#grid").scroll_to_widget(tile, animate=False)
        self.update_footer()

    def update_footer(self) -> None:
        count = f"{len(self.shown)}/{len(self.apps)}"
        mode = "" if self.graphics else "  ·  block icons"
        self.query_one("#footer").update(
            f"arrows move  ·  enter open  ·  esc quit{mode}  ·  {count}"
        )

    def action_move(self, dx: int, dy: int) -> None:
        if not self.shown:
            return
        index = self.cursor + dx + dy * self.grid_columns
        if dy and not 0 <= index < len(self.shown):
            index = self.cursor  # no row there: stay
        self.select(index)

    def action_launch(self) -> None:
        if self.shown:
            self.exit(self.shown[self.cursor].app_entry)

    # --------------------------------------------------------------- icons

    @work(thread=True, exclusive=True)
    def load_icons(self, apps: list[AppEntry]) -> None:
        # Visible-first order, in small batches so icons pop in as they come.
        apps = sorted(
            apps,
            key=lambda a: (
                self.shown.index(self.tiles[a.path])
                if self.tiles[a.path] in self.shown
                else len(self.shown)
            ),
        )
        for start in range(0, len(apps), 12):
            batch = apps[start : start + 12]
            try:
                extract_icons(batch)
            except (OSError, subprocess.SubprocessError):
                return
            self.call_from_thread(self.icons_ready, batch)

    def icons_ready(self, apps: list[AppEntry]) -> None:
        for app in apps:
            icon_file = app.icon_file
            if icon_file.exists():
                self.tiles[app.path].icon.set_icon(icon_file)

    @work(thread=True)
    def prune_icon_cache(self) -> None:
        keep = {app.icon_file.name for app in self.apps}
        for file in ICON_DIR.glob("*.png"):
            if file.name not in keep:
                file.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--icons",
        choices=("auto", "graphics", "blocks"),
        default="auto",
        help="auto: real images if the terminal supports them, else blocks",
    )
    args = parser.parse_args()
    graphics = {
        "auto": terminal_has_graphics(),
        "graphics": True,
        "blocks": False,
    }[args.icons]

    app = AppLauncher(graphics=graphics)
    chosen = app.run()
    if chosen is None:
        return

    app.history[chosen.path] = app.history.get(chosen.path, 0) + 1
    save_history(app.history)
    subprocess.Popen(
        ("open", chosen.path),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


if __name__ == "__main__":
    main()
