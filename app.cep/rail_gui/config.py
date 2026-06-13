"""
Configuration file manager for theme persistence and app settings
Stores and loads user preferences from config.json
"""

import json
import os
from pathlib import Path


CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

DEFAULT_CONFIG = {
    "theme": "dark",  # "dark" or "light"
    "last_session_path": None,
    "window_geometry": {
        "width": 1400,
        "height": 900,
        "x": None,
        "y": None,
    },
    "auto_save": True,
}


def load_config():
    """Load configuration from config.json, or return defaults if not found"""
    if not os.path.exists(CONFIG_FILE):
        return DEFAULT_CONFIG.copy()
    
    try:
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
        # Merge with defaults to ensure all keys exist
        merged = DEFAULT_CONFIG.copy()
        merged.update(config)
        return merged
    except (json.JSONDecodeError, IOError):
        return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save configuration to config.json"""
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=4)
        return True
    except IOError:
        return False


def get_theme():
    """Get the current theme setting"""
    config = load_config()
    return config.get("theme", "dark")


def set_theme(theme):
    """Set and save the theme preference"""
    config = load_config()
    config["theme"] = theme
    save_config(config)


def get_last_session_path():
    """Get the path to the last saved session file"""
    config = load_config()
    return config.get("last_session_path")


def set_last_session_path(path):
    """Set and save the last session path"""
    config = load_config()
    config["last_session_path"] = path
    save_config(config)


def get_window_geometry():
    """Get saved window geometry"""
    config = load_config()
    return config.get("window_geometry", DEFAULT_CONFIG["window_geometry"])


def set_window_geometry(width, height, x=None, y=None):
    """Save window geometry"""
    config = load_config()
    config["window_geometry"] = {
        "width": width,
        "height": height,
        "x": x,
        "y": y,
    }
    save_config(config)
