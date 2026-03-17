"""Handles the logic for the config validation, reading, and creating.

This module defines the configuration structure and utilities to manage
the 'pluGET_config.yaml' file.
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple, Union, Optional

try:
    from ruamel.yaml import YAML
except ImportError:
    try:
        from ruamel_yaml import YAML
    except ImportError:
        print("Error: ruamel.yaml not found. Please install it with: pip install ruamel.yaml")
        sys.exit(1)

from rich.console import Console


class ConfigValue:
    """Holds all the available configuration values from the config file.
    
    Attributes:
        connection (str): Type of connection ('local', 'sftp', 'ftp').
        path_to_plugin_folder (Path): Local path to plugins.
        local_seperate_download_path (bool): Whether to use a separate download path locally.
        local_path_to_seperate_download_path (Path): The separate local download path.
        server (str): Remote server address.
        username (str): Remote username.
        password (str): Remote password.
        sftp_port (int): Port for SFTP.
        ftp_port (int): Port for FTP.
        remote_seperate_download_path (bool): Whether to use a separate download path remotely.
        remote_path_to_seperate_download_path (str): The separate remote download path.
        remote_plugin_folder_on_server (str): Path to plugins on the remote server.
        github_token (Optional[str]): GitHub Personal Access Token for higher rate limits.
    """

    _config_path: Path = Path("pluGET_config.yaml")
    _instance: Optional['ConfigValue'] = None

    @classmethod
    def set_config_path(cls, path: Union[str, Path]) -> None:
        """Sets the configuration file path globally and resets the instance."""
        cls._config_path = Path(path)
        cls._instance = None

    @classmethod
    def get_config_path(cls) -> Path:
        """Returns the current configuration file path."""
        return cls._config_path

    @classmethod
    def get_instance(cls) -> 'ConfigValue':
        """Returns the singleton instance of ConfigValue."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self) -> None:
        """Initializes ConfigValue by loading data from the YAML file."""
        # Note: In a true singleton, we might want to prevent direct instantiation,
        # but for this refactor, we'll keep it simple.
        yaml = YAML()
        config_path = self.get_config_path()
        print(f"Debug: ConfigValue loading from {config_path}")
        
        if not config_path.exists():
            # Fallback or error handling if file doesn't exist when class is instantiated
            # Ideally check_config() ensures existence before this class is called.
            pass

        try:
            with config_path.open("r", encoding="utf-8") as config_file:
                data: Dict[str, Any] = yaml.load(config_file)
        except (OSError, Exception) as e:
            print(f"Critical Error: Could not read config file: {e}")
            sys.exit(1)

        self.github_token: Optional[str] = None
        if "General" in data and "GitHubToken" in data["General"]:
            token = str(data["General"]["GitHubToken"])
            if token and token.lower() != "none" and token != "PASTE_TOKEN_HERE":
                self.github_token = token

        self.connection: str = str(data["Connection"]).lower()
        self.path_to_plugin_folder: Path = Path(data["Local"]["PathToPluginFolder"])
        self.local_seperate_download_path: bool = bool(
            data["Local"]["SeperateDownloadPath"]
        )
        self.local_path_to_seperate_download_path: Path = Path(
            data["Local"]["PathToSeperateDownloadPath"]
        )
        self.server: str = str(data["Remote"]["Server"])
        self.username: str = str(data["Remote"]["Username"])
        self.password: str = str(data["Remote"]["Password"])
        self.sftp_port: int = int(data["Remote"]["SFTP_Port"])
        self.ftp_port: int = int(data["Remote"]["FTP_Port"])
        self.remote_seperate_download_path: bool = bool(
            data["Remote"]["SeperateDownloadPath"]
        )
        # Remote paths remain strings as Path() is OS-dependent (local Windows vs remote Linux)
        self.remote_path_to_seperate_download_path: str = str(
            data["Remote"]["PathToSeperateDownloadPath"]
        )
        self.remote_plugin_folder_on_server: str = str(
            data["Remote"]["PluginFolderOnServer"]
        )


# Backward compatibility alias if other files import 'config_value'
def config_value() -> ConfigValue:
    """Returns the singleton ConfigValue instance."""
    return ConfigValue.get_instance()


def check_config() -> None:
    """Checks if the config file exists.

    If the configuration file does not exist in the current directory,
    it creates a new default configuration and exits the program.
    """
    config_path = ConfigValue.get_config_path()
    if not config_path.is_file():
        create_config()
    return None


def create_config() -> None:
    """Creates the YAML config file with default values and exits the program.
    
    This function writes the default configuration to the disk
    and prompts the user to edit it before restarting.
    """
    config_path = ConfigValue.get_config_path()
    configuration = """\
#
# Configuration File for pluGET
# https://www.github.com/Neocky/pluGET 
#

    General:
  # GitHub Personal Access Token to increase API rate limits (highly recommended)
  # Create one at: https://github.com/settings/tokens (no scopes required for public data)
        GitHubToken: PASTE_TOKEN_HERE

# What should be used for the connection (local, sftp, ftp)
    Connection: local

    Local:
        PathToPluginFolder: C:/Users/USER/Desktop/plugins
  # If a different folder should be used to store the updated plugins change to (True/False) and the path below
        SeperateDownloadPath : False
        PathToSeperateDownloadPath: C:/Users/USER/Desktop/plugins

    Remote:
        Server: 0.0.0.0
        Username: user
        Password: password
  # If a different Port for SFTP/FTP will be used
        SFTP_Port: 22
        FTP_Port: 21
  # If a different folder should be used to store the updated plugins change to (True/False) and the path below
        SeperateDownloadPath : False
        PathToSeperateDownloadPath: /plugins/updated
  # Change the path below if the plugin folder path is different on the SFTP/FTP server (Change only if you know what you are doing)
        PluginFolderOnServer: /plugins
    """
    yaml = YAML()
    code = yaml.load(configuration)
    
    try:
        with open(config_path, "w", encoding="utf-8") as config_file:
            yaml.dump(code, config_file)
    except OSError as e:
        print(f"Error creating config file: {e}")
        sys.exit(1)

    config_file_path = os.path.abspath(config_path)
    print(f"Path of config file: {config_file_path}")
    print("Config created. Edit config before executing again!")
    input("Press any key + enter to exit...")
    sys.exit()


def validate_config() -> None:
    """Validates critical configuration variables.

    Checks if the 'Connection' setting in the config is valid.
    Exits the program if invalid settings are found.
    """
    accepted_values: Tuple[str, ...] = ("local", "sftp", "ftp")
    exit_afterwards = False
    
    # Load config logic
    try:
        config = config_value()
    except Exception:
        # ConfigValue handles its own exit on failure usually
        return

    console = Console()
    
    if config.connection not in accepted_values:
        console.print(
            f"Error in Config! Accepted values for key 'Connection' are {accepted_values}",
            style="bright_red",
        )
        exit_afterwards = True
        
    if exit_afterwards:
        sys.exit()
