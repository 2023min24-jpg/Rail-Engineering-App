"""
Theme system with Dark/Light mode support
Colors, fonts, and styling constants for the Rail Haulage GUI
"""

import json
import os

# ─────────────────────────────────────────────
#  TYPOGRAPHY (SHARED)
# ─────────────────────────────────────────────

# Centralized font definitions used by the UI (see redesign spec)
FONTS = {
    "heading":    ("Segoe UI", 16, "bold"),
    "subheading": ("Segoe UI", 13, "bold"),
    "label":      ("Segoe UI", 11, "normal"),
    "input":      ("Segoe UI", 11, "normal"),
    "data":       ("Courier New", 11, "normal"),
    "caption":    ("Segoe UI", 9, "normal"),
    "button":     ("Segoe UI", 11, "bold"),
    "tab":        ("Segoe UI", 10, "bold"),
}

# Backwards-compatible aliases used by existing modules
FONT_TITLE = FONTS["heading"]
FONT_SUBTITLE = FONTS["subheading"]
FONT_LABEL = FONTS["label"]
FONT_LABEL_BOLD = (FONTS["label"][0], FONTS["label"][1], "bold")
FONT_HEADER = (FONTS["subheading"][0], FONTS["subheading"][1], "bold")
FONT_RESULT = FONTS["data"]

# ─────────────────────────────────────────────
#  LAYOUT DIMENSIONS (SHARED)
# ─────────────────────────────────────────────

LEFT_PANEL_WIDTH = 200
LEFT_PANEL_PAD = 10

CENTER_PANEL_WIDTH = 500
CENTER_PANEL_PAD = 15

RIGHT_PANEL_WIDTH = 450
RIGHT_PANEL_PAD = 10

# Per redesign spec
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 650

# Header / toolbar / status bar sizes
HEADER_HEIGHT = 56
TOOLBAR_HEIGHT = 40
STATUSBAR_HEIGHT = 24

ENTRY_WIDTH = 120
ENTRY_HEIGHT = 32

BUTTON_HEIGHT = 40
BUTTON_WIDTH_FULL = 280

# ─────────────────────────────────────────────
#  DARK THEME
# ─────────────────────────────────────────────

DARK_THEME = {
    "name": "dark",
    "BG_MAIN": "#12151a",
    "HEADER_BG": "#1e2a3a",
    "HEADER_BORDER_BOTTOM": "#0078d4",
    "SIDEBAR_BG": "#16202e",
    "SIDEBAR_TEXT": "#9fb6d6",
    "BG_PANEL": "#1b2633",
    "CONTENT_CARD_BG": "#1e2a3a",
    "BG_INPUT": "#2a3142",
    "BG_BORDER": "#3a4a5c",
    "ACCENT_PRIMARY": "#0078d4",
    "ACCENT_HOVER": "#1a3a5c",
    "ACCENT_SECONDARY": "#00b4d8",
    "TEXT_PRIMARY": "#e6eef8",
    "TEXT_LABEL": "#a9bacb",
    "TEXT_SECTION": "#cbe7ff",
    "TEXT_ERROR": "#ff6b6b",
    "TEXT_SUCCESS": "#7bd389",
    "MPL_FIGURE_BG": "#121315",
    "MPL_AXES_BG": "#121315",
    "MPL_GRID_COLOR": "#2a2a3a",
    "MPL_TEXT_COLOR": "#e6eef8",
    "MPL_TICK_COLOR": "#e6eef8",
}

# ─────────────────────────────────────────────
#  LIGHT THEME
# ─────────────────────────────────────────────

LIGHT_THEME = {
    "name": "light",
    "BG_MAIN": "#f0f5fb",
    "HEADER_BG": "#e9f2fb",
    "HEADER_BORDER_BOTTOM": "#0078d4",
    "SIDEBAR_BG": "#dce8f5",
    "SIDEBAR_TEXT": "#1a1a2e",
    "BG_PANEL": "#ffffff",
    "CONTENT_CARD_BG": "#f0f5fb",
    "BG_INPUT": "#ffffff",
    "BG_BORDER": "#c0ccd8",
    "ACCENT_PRIMARY": "#0078d4",
    "ACCENT_HOVER": "#1a3a5c",
    "ACCENT_SECONDARY": "#00b4d8",
    "TEXT_PRIMARY": "#1a1a2e",
    "TEXT_LABEL": "#44546a",
    "TEXT_SECTION": "#0078d4",
    "TEXT_ERROR": "#d13438",
    "TEXT_SUCCESS": "#107c10",
    "MPL_FIGURE_BG": "#ffffff",
    "MPL_AXES_BG": "#ffffff",
    "MPL_GRID_COLOR": "#e8e8e8",
    "MPL_TEXT_COLOR": "#1a1a2e",
    "MPL_TICK_COLOR": "#1a1a2e",
}

# ─────────────────────────────────────────────
#  CURRENT ACTIVE THEME (DEFAULT: DARK)
# ─────────────────────────────────────────────

_current_theme = DARK_THEME.copy()

# Export current theme colors as module-level variables for backward compatibility
BG_MAIN = _current_theme["BG_MAIN"]
HEADER_BG = _current_theme.get("HEADER_BG", _current_theme["BG_PANEL"])
HEADER_BORDER_BOTTOM = _current_theme.get("HEADER_BORDER_BOTTOM", _current_theme.get("ACCENT_PRIMARY"))
SIDEBAR_BG = _current_theme.get("SIDEBAR_BG", _current_theme["BG_PANEL"])
SIDEBAR_TEXT = _current_theme.get("SIDEBAR_TEXT", _current_theme.get("TEXT_PRIMARY"))
BG_PANEL = _current_theme["BG_PANEL"]
CONTENT_CARD_BG = _current_theme.get("CONTENT_CARD_BG", BG_PANEL)
BG_INPUT = _current_theme["BG_INPUT"]
BG_BORDER = _current_theme["BG_BORDER"]
ACCENT_PRIMARY = _current_theme["ACCENT_PRIMARY"]
ACCENT_HOVER = _current_theme["ACCENT_HOVER"]
ACCENT_SECONDARY = _current_theme["ACCENT_SECONDARY"]
TEXT_PRIMARY = _current_theme["TEXT_PRIMARY"]
TEXT_LABEL = _current_theme["TEXT_LABEL"]
TEXT_SECTION = _current_theme["TEXT_SECTION"]
TEXT_ERROR = _current_theme["TEXT_ERROR"]
TEXT_SUCCESS = _current_theme["TEXT_SUCCESS"]

BUTTON_STYLE = {
    "fg_color": ACCENT_PRIMARY,
    "hover_color": ACCENT_HOVER,
    "text_color": TEXT_PRIMARY,
    "corner_radius": 6,
    "border_width": 0,
}

BUTTON_OUTLINE = {
    "fg_color": "transparent",
    "hover_color": BG_BORDER,
    "text_color": TEXT_PRIMARY,
    "corner_radius": 4,
    "border_width": 1,
    "border_color": BG_BORDER,
}

ENTRY_STYLE = {
    "fg_color": BG_INPUT,
    "border_color": BG_BORDER,
    "border_width": 1,
    "text_color": TEXT_PRIMARY,
    "placeholder_text_color": "#666666",
}

MPL_FIGURE_BG = _current_theme["MPL_FIGURE_BG"]
MPL_AXES_BG = _current_theme["MPL_AXES_BG"]
MPL_GRID_COLOR = _current_theme["MPL_GRID_COLOR"]
MPL_LINE_COLOR = ACCENT_PRIMARY
MPL_LINE_COLOR_ALT = ACCENT_SECONDARY
MPL_TEXT_COLOR = _current_theme["MPL_TEXT_COLOR"]
MPL_TICK_COLOR = _current_theme["MPL_TICK_COLOR"]

MPL_STYLE = {
    "figure.facecolor": MPL_FIGURE_BG,
    "axes.facecolor": MPL_AXES_BG,
    "axes.edgecolor": BG_BORDER,
    "axes.labelcolor": TEXT_PRIMARY,
    "xtick.color": MPL_TICK_COLOR,
    "ytick.color": MPL_TICK_COLOR,
    "grid.color": MPL_GRID_COLOR,
    "grid.linestyle": "--",
    "grid.alpha": 0.3,
    "text.color": TEXT_PRIMARY,
    "legend.facecolor": MPL_AXES_BG,
    "legend.edgecolor": BG_BORDER,
    "legend.labelcolor": TEXT_PRIMARY,
}


def apply_mpl_style():
    """Apply Matplotlib style programmatically to ensure consistent color cycles.

    Use this function from modules before drawing figures so that color cycles,
    grid and label colors match the current theme.
    """
    try:
        import matplotlib.pyplot as plt
        from cycler import cycler
        plt.rcParams.update(MPL_STYLE)
        colors = [MPL_LINE_COLOR, MPL_LINE_COLOR_ALT]
        plt.rcParams['axes.prop_cycle'] = cycler('color', colors)
    except Exception:
        pass


def style_axes(ax, title=None):
    """Apply consistent figure styling to Matplotlib axes."""
    try:
        ax.set_facecolor(MPL_AXES_BG)
        ax.grid(True, color=MPL_GRID_COLOR, linestyle='--', linewidth=0.8, alpha=0.5)
        for spine in ax.spines.values():
            spine.set_color(BG_BORDER)
        ax.tick_params(colors=MPL_TICK_COLOR, labelcolor=MPL_TICK_COLOR)
        if title is not None:
            ax.set_title(title, color=TEXT_SECTION, fontsize=12, pad=12)
        legend = ax.get_legend()
        if legend is not None:
            legend.get_frame().set_facecolor(MPL_AXES_BG)
            legend.get_frame().set_edgecolor(BG_BORDER)
            for text in legend.get_texts():
                text.set_color(TEXT_PRIMARY)
    except Exception:
        pass


# ─────────────────────────────────────────────
#  THEME MANAGEMENT FUNCTIONS
# ─────────────────────────────────────────────

def set_theme(theme_dict):
    """Apply a theme dictionary (DARK_THEME or LIGHT_THEME) globally"""
    global _current_theme
    global BG_MAIN, HEADER_BG, HEADER_BORDER_BOTTOM, SIDEBAR_BG, SIDEBAR_TEXT, BG_PANEL, CONTENT_CARD_BG, BG_INPUT, BG_BORDER
    global ACCENT_PRIMARY, ACCENT_HOVER, ACCENT_SECONDARY
    global TEXT_PRIMARY, TEXT_LABEL, TEXT_SECTION, TEXT_ERROR, TEXT_SUCCESS
    global BUTTON_STYLE, BUTTON_OUTLINE, ENTRY_STYLE
    global MPL_FIGURE_BG, MPL_AXES_BG, MPL_GRID_COLOR, MPL_TEXT_COLOR, MPL_TICK_COLOR, MPL_LINE_COLOR, MPL_LINE_COLOR_ALT, MPL_STYLE

    _current_theme = theme_dict.copy()

    # Update all color variables
    BG_MAIN = _current_theme["BG_MAIN"]
    HEADER_BG = _current_theme.get("HEADER_BG", _current_theme["BG_PANEL"])
    HEADER_BORDER_BOTTOM = _current_theme.get("HEADER_BORDER_BOTTOM", _current_theme.get("ACCENT_PRIMARY"))
    SIDEBAR_BG = _current_theme.get("SIDEBAR_BG", _current_theme["BG_PANEL"])
    SIDEBAR_TEXT = _current_theme.get("SIDEBAR_TEXT", _current_theme.get("TEXT_PRIMARY"))
    BG_PANEL = _current_theme["BG_PANEL"]
    CONTENT_CARD_BG = _current_theme.get("CONTENT_CARD_BG", BG_PANEL)
    BG_INPUT = _current_theme["BG_INPUT"]
    BG_BORDER = _current_theme["BG_BORDER"]
    ACCENT_PRIMARY = _current_theme["ACCENT_PRIMARY"]
    ACCENT_HOVER = _current_theme["ACCENT_HOVER"]
    ACCENT_SECONDARY = _current_theme["ACCENT_SECONDARY"]
    TEXT_PRIMARY = _current_theme["TEXT_PRIMARY"]
    TEXT_LABEL = _current_theme["TEXT_LABEL"]
    TEXT_SECTION = _current_theme["TEXT_SECTION"]
    TEXT_ERROR = _current_theme["TEXT_ERROR"]
    TEXT_SUCCESS = _current_theme["TEXT_SUCCESS"]

    # Maintain derived style dictionaries for buttons, entries and matplotlib
    BUTTON_STYLE = {
        "fg_color": ACCENT_PRIMARY,
        "hover_color": ACCENT_HOVER,
        "text_color": TEXT_PRIMARY,
        "corner_radius": 6,
        "border_width": 0,
    }

    BUTTON_OUTLINE = {
        "fg_color": "transparent",
        "hover_color": BG_BORDER,
        "text_color": TEXT_PRIMARY,
        "corner_radius": 4,
        "border_width": 1,
        "border_color": BG_BORDER,
    }

    ENTRY_STYLE = {
        "fg_color": BG_INPUT,
        "border_color": BG_BORDER,
        "border_width": 1,
        "text_color": TEXT_PRIMARY,
        "placeholder_text_color": "#666666",
    }

    MPL_FIGURE_BG = _current_theme["MPL_FIGURE_BG"]
    MPL_AXES_BG = _current_theme["MPL_AXES_BG"]
    MPL_GRID_COLOR = _current_theme["MPL_GRID_COLOR"]
    MPL_TEXT_COLOR = _current_theme["MPL_TEXT_COLOR"]
    MPL_TICK_COLOR = _current_theme["MPL_TICK_COLOR"]
    MPL_LINE_COLOR = ACCENT_PRIMARY
    MPL_LINE_COLOR_ALT = ACCENT_SECONDARY
    MPL_STYLE = {
        "figure.facecolor": MPL_FIGURE_BG,
        "axes.facecolor": MPL_AXES_BG,
        "axes.edgecolor": BG_BORDER,
        "axes.labelcolor": TEXT_PRIMARY,
        "xtick.color": MPL_TICK_COLOR,
        "ytick.color": MPL_TICK_COLOR,
        "grid.color": MPL_GRID_COLOR,
        "grid.linestyle": "--",
        "grid.alpha": 0.3,
        "text.color": TEXT_PRIMARY,
        "legend.facecolor": MPL_AXES_BG,
        "legend.edgecolor": BG_BORDER,
        "legend.labelcolor": TEXT_PRIMARY,
    }

    BUTTON_STYLE.update({
        "fg_color": ACCENT_PRIMARY,
        "hover_color": ACCENT_HOVER,
        "text_color": TEXT_PRIMARY,
    })

    BUTTON_OUTLINE.update({
        "hover_color": BG_BORDER,
        "text_color": TEXT_PRIMARY,
        "border_color": BG_BORDER,
    })

    ENTRY_STYLE.update({
        "fg_color": BG_INPUT,
        "border_color": BG_BORDER,
        "text_color": TEXT_PRIMARY,
    })

    MPL_STYLE.update({
        "figure.facecolor": MPL_FIGURE_BG,
        "axes.facecolor": MPL_AXES_BG,
        "axes.edgecolor": BG_BORDER,
        "axes.labelcolor": TEXT_PRIMARY,
        "xtick.color": MPL_TICK_COLOR,
        "ytick.color": MPL_TICK_COLOR,
        "grid.color": MPL_GRID_COLOR,
        "text.color": TEXT_PRIMARY,
        "legend.facecolor": MPL_AXES_BG,
        "legend.edgecolor": BG_BORDER,
        "legend.labelcolor": TEXT_PRIMARY,
    })


def get_current_theme_name():
    """Return the name of the currently active theme"""
    return _current_theme.get("name", "dark")


def get_color(color_name):
    """Get a color from the current theme"""
    return _current_theme.get(color_name, "#ffffff")
