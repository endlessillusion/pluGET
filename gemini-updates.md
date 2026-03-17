# 🚚 pluGET - Gemini CLI Updates

This file tracks the architectural and functional changes made to pluGET to support dynamic configuration file selection and improve system stability.

## 📁 Updated Files

### 1. `src/handlers/handle_config.py`
- **Change:** Introduced a singleton pattern to the `ConfigValue` class.
- **Reason:** Ensuring that the configuration path and the loaded data are consistent across all modules. Previously, each import could potentially trigger a new instance with default values.
- **Change:** Added `set_config_path` and `get_config_path` class methods.
- **Reason:** Allows the application entry point to override the default `pluGET_config.yaml` path before any other module attempts to read the configuration.
- **Change:** Updated `config_value` from a class alias to a function returning the singleton instance.
- **Reason:** Provides a stable, idiomatic way for other modules to access the current configuration without worrying about instantiation logic.
- **Change:** Added debug logging to the `__init__` method.
- **Reason:** To verify exactly which file is being loaded during the initialization process and diagnose silent loading failures.

### 2. `pluget.py`
- **Change:** Added `--config` (`-c`) command-line argument.
- **Reason:** Fulfills the primary requirement to allow users to select different configuration files for different server environments.
- **Change:** Integrated `ConfigValue` path setting and singleton initialization at the very start of the `main()` function.
- **Reason:** Ensures the custom configuration is locked in before any requirement checks (like SFTP connectivity) are performed.
- **Change:** Added a sequence of initialization debug prints.
- **Reason:** Provides transparency into the startup sequence (`rename title` -> `check config` -> `validate` -> `API test` -> `requirements check`) to identify where the app might hang.

### 3. `src/plugin/plugin_updatechecker.py`
- **Change:** Added a fallback for `plugin_list` (e.g., `plugin_list = sftp_list_all(connection) or []`).
- **Reason:** The `rich.progress.track` function requires an iterable. If a connection failed or a directory was empty, it could receive `None`, causing the "unresponsive" behavior reported.
- **Change:** Added debug prints for command execution and item counts.
- **Reason:** To confirm that the `check` command is actually receiving the "all" parameter and to see how many plugins were successfully discovered in the target folder.

### 4. `README.md`
- **Change:** Added documentation for the new `--config` argument.
- **Reason:** Ensures users know how to utilize the new feature and provides clear examples for both the long and short flag variants.

### 5. Recursive Plugin Searching (Nested Addons)
- **Change:** Updated `check_update_available_installed_plugins` (Local), `sftp_list_all` (SFTP), and `ftp_list_all` (FTP) to recursively search directories.
- **Reason:** To detect plugins and addons that are placed in subdirectories.
- **Change:** Modified `plugin_file_name` and `plugin_file_version` extraction logic to only use the `os.path.basename` of the file path.
- **Reason:** Prevented folder names from interfering with the regex used to determine plugin versions and names.
- **Change:** Updated all download handlers (`Spigot`, `Modrinth`, `GitHub`) and upload handlers to accept an optional `relative_path`.
- **Reason:** Ensures that when a nested plugin is updated, the new version is uploaded directly into its original subdirectory instead of the root plugin folder.

### 6. Interactive Custom Plugin Sources
- **Change:** Implemented a new configuration file `custom-plugins.yaml` managed by `src/handlers/handle_custom_plugins.py`.
- **Reason:** To persistently store mapping of custom plugins that are not automatically found on Spigot, Modrinth, or GitHub, or have older versions on the platform.
- **Change:** Added interactive prompting to `check_update_available_installed_plugins` (in interactive mode).
- **Reason:** Prompts the user to enter a URL if a plugin cannot be found or if its found version is older than the installed local version.
- **Change:** Created `src/utils/url_parser.py`.
- **Reason:** Automatically detects the plugin platform (Spigot, Modrinth, GitHub) from the user-provided URL or treats it as a custom direct download link.
- **Change:** Added `download_custom_plugin` to `src/plugin/plugin_downloader.py`.
- **Reason:** Allows downloading `.jar` files from direct arbitrary URLs.

### 7. Dependency Robustness (ruamel.yaml)
- **Change:** Updated `src/handlers/handle_config.py` and `src/handlers/handle_custom_plugins.py` to use a more robust import style for `ruamel.yaml`.
- **Reason:** Resolves `ModuleNotFoundError` by attempting to import from multiple common namespaces (`ruamel.yaml` and `ruamel_yaml`) and provides a clear installation instruction if the package is missing.

### 8. Custom Source Versioning & Manual Overrides
- **Change:** Updated `src/utils/url_parser.py` to fetch the latest version name during URL verification.
- **Reason:** Ensures that manually provided URLs (Spigot, Modrinth, GitHub) correctly display the latest version and update status instead of "Unknown".
- **Change:** Enhanced `check_update_available_installed_plugins` to detect if an auto-discovered source has a version *older* than the local file and prompt for a new URL.
- **Reason:** Allows users to correct cases where pluGET auto-discovers an abandoned or outdated mirror of a plugin.
- **Change:** Added a "Manual Override Loop" to `check_installed_plugins`.
- **Reason:** After a `check_all` in interactive mode, the user is now asked if they want to override any download sources, providing a convenient way to manually map plugins without waiting for an automated failure.

### 9. GitHub Versioning Fallback & Manual Override Refinement
- **Change:** Updated `src/utils/url_parser.py` and `src/platforms/github_handler.py` to fallback to GitHub tags if no official releases are found.
- **Reason:** Fixes "N/A" versioning for GitHub repositories that use tags but do not create official releases.
- **Change:** Updated `src/plugin/plugin_updatechecker.py` to prioritize `custom-plugins.yaml` data and bypass searching if a manual mapping exists.
- **Reason:** Ensures that manually provided URLs are actually used for version checking instead of being overridden by an automated search.
- **Change:** Refined the "Manual Override Loop" to correctly update the `Plugin` object state and persistence.

### 10. GitHub API Rate Limit Support
- **Change:** Added `GitHubToken` field to the `General` section of `pluGET_config.yaml`.
- **Reason:** Allows users to provide a Personal Access Token (PAT) to increase their GitHub API rate limit from 60 to 5,000 requests per hour.
- **Change:** Updated `api_do_request` in `src/utils/utilities.py` to automatically include the GitHub token in request headers and handle 403 Rate Limit errors gracefully.
- **Reason:** Provides a clear suggestion to the user on how to fix the issue when they hit the unauthenticated rate limit.

### 11. Configuration Initialization Fix
- **Change:** Reordered the startup sequence in `pluget.py` to call `check_config()` before `ConfigValue.get_instance()`.
- **Reason:** Fixed a bug where the application would crash if the configuration file was missing, because it tried to load the singleton instance before checking if the file existed to create it.
- **Change:** Verified that `create_config()` correctly includes the new `General` section with `GitHubToken` and explanatory comments in the default template.

### 12. Bug Fixes (Missing Imports)
- **Change:** Added `import os` to `src/platforms/github_handler.py` and `src/platforms/modrinth_handler.py`.
- **Reason:** Fixed `NameError: name 'os' is not defined` that occurred when downloading or updating plugins from these platforms.

---
*Generated by Gemini CLI*
