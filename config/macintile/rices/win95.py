"""Windows 95: a grey taskbar, a flag Start button, quick-launch icons,
the groups, and a sunken tray with the volume and the clock."""

from macintile import bar, widget
from macintile.decoration import Border, Pill
from macintile.lazy import lazy
from macintile.popupstyle import RetroStyle

grey, navy = "#c0c0c0", "#000080"
# MS Sans Serif, Windows 95's own UI font (its TrueType version ships with
# macOS; regular only, so bold text shows regular)
FONT = "Microsoft Sans Serif"
# the icons: Symbols Nerd Font (glyphs only), in ~/Library/Fonts
NF = "Symbols Nerd Font"
widget_defaults = dict(font=FONT, fontsize=12, foreground="#000000", padding=7)

# a taskbar: along the bottom, its menus opening upward
position = "bottom"
wallpaper = "windows95.jpeg"  # in ../assets

popup = RetroStyle(theme="win95", font=FONT, fontsize=12)
# the Start button: the flag and "Start" share one raised grey button
start_button = Pill(
    color=grey, radius=0, margin_y=3, border="#808080", border_width=1, group=True
)
# the sunken tray: one box around the volume and the clock
tray = Border(color="#808080", width=1, radius=0, margin_x=1, margin_y=3, group=True)

FLAG = "\U000f0a21"  # nf-md-microsoft_windows_classic
CHROME = "\U000f02af"  # nf-md-google_chrome
TERMINAL = ""  # nf-oct-terminal
FOLDER = "\U000f024b"  # nf-md-folder
OUTLOOK = "\U000f0d22"  # nf-md-microsoft_outlook
TEAMS = "\U000f02bb"  # nf-md-microsoft_teams
SPEAKER = "\U000f057e"  # nf-md-volume_high


def launcher(glyph, cmd):
    """A quick-launch icon: click it to run ``cmd``."""
    return widget.TextBox(
        glyph,
        font=NF,
        fontsize=15,
        padding=4,
        mouse_callbacks={"Button1": lazy.spawn(cmd)},
    )


def groove():
    """The etched line between the taskbar's sections."""
    return widget.Sep(foreground="#808080", size_percent=65, padding=4)


def make_bar(work):
    widgets = [
        # Start: the flag (click it too) and the label, one button
        widget.TextBox(
            FLAG,
            font=NF,
            fontsize=15,
            padding=4,
            popup=popup,
            decorations=[start_button],
            mouse_callbacks={"Button1": lazy.open_apple_menu()},
        ),
        widget.AppleLogo(
            text="Start", padding=5, popup=popup, decorations=[start_button]
        ),
        groove(),
        # quick launch
        launcher(OUTLOOK, "open -a 'Microsoft Outlook'"),
        launcher(TEAMS, "open -a 'Microsoft Teams'"),
        launcher(CHROME, "open -na 'Google Chrome' --args --new-window"),
        launcher(TERMINAL, "open -na Alacritty"),
        launcher(FOLDER, "open ~"),
        groove(),
        # the groups, right of the icons; the shown one pressed in
        widget.GroupBox(
            active="#000000",
            inactive="#808080",
            highlight_method="block",
            this_current_screen_border="#a0a0a0",
            this_screen_border="#b0b0b0",
            other_screen_border="#b0b0b0",
            block_highlight_text_color="#000000",
            spacing=3,
        ),
        widget.Spacer(),
    ]
    # the tray: work's VPN and Cerberus (on the work machine), the volume
    # and the clock, side by side in one sunken box
    if work:
        widgets += [
            widget.VPN(
                update_interval=5,
                connected_foreground="#008000",
                disconnected_foreground="#808080",
                decorations=[tray],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("GlobalProtect")},
            ),
            widget.TextBox(
                "Cerberus",
                popup=popup,
                decorations=[tray],
                mouse_callbacks={"Button1": lazy.open_menu_bar_item("Cerberus")},
            ),
        ]
    widgets += [
        widget.Volume(
            format=SPEAKER,
            font=NF,
            fontsize=14,
            padding=5,
            popup=popup,
            decorations=[tray],
        ),
        widget.Clock(format="%-I:%M %p", padding=6, decorations=[tray]),
    ]
    return bar.Bar(widgets, 30, background=grey)
