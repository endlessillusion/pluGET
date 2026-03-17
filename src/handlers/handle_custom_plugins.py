import os
import sys
try:
    from ruamel.yaml import YAML
except ImportError:
    try:
        from ruamel_yaml import YAML
    except ImportError:
        # Fallback to standard print if rich not available or just for simplicity here
        print("Error: ruamel.yaml not found. Please install it with: pip install ruamel.yaml")
        sys.exit(1)

from typing import Dict, Any, Optional
from pathlib import Path
from src.utils.console_output import rich_print_error

CUSTOM_PLUGINS_FILE = "custom-plugins.yaml"

def load_custom_plugins() -> Dict[str, Any]:
    """Loads the custom plugins configuration file."""
    if not os.path.exists(CUSTOM_PLUGINS_FILE):
        return {}
    
    yaml = YAML()
    try:
        with open(CUSTOM_PLUGINS_FILE, "r", encoding="utf-8") as file:
            data = yaml.load(file)
            return data if data is not None else {}
    except Exception as e:
        rich_print_error(f"Error reading {CUSTOM_PLUGINS_FILE}: {e}")
        return {}

def save_custom_plugins(data: Dict[str, Any]) -> None:
    """Saves the custom plugins configuration file."""
    yaml = YAML()
    yaml.indent(mapping=2, sequence=4, offset=2)
    try:
        with open(CUSTOM_PLUGINS_FILE, "w", encoding="utf-8") as file:
            yaml.dump(data, file)
    except Exception as e:
        rich_print_error(f"Error writing {CUSTOM_PLUGINS_FILE}: {e}")

def get_custom_plugin(plugin_name: str) -> Optional[Dict[str, Any]]:
    """Gets the custom configuration for a specific plugin."""
    data = load_custom_plugins()
    return data.get(plugin_name)

def add_custom_plugin(plugin_name: str, repository: str, repository_data: list) -> None:
    """Adds or updates a custom plugin configuration."""
    data = load_custom_plugins()
    data[plugin_name] = {
        "repository": repository,
        "repository_data": repository_data
    }
    save_custom_plugins(data)
