import re
import requests
from typing import Tuple, Optional, List
from src.utils.utilities import api_do_request
from src.utils.console_output import rich_print_error

def parse_and_verify_url(url: str) -> Optional[Tuple[str, List, str]]:
    """
    Parses a user-provided URL, determines the platform, and verifies its existence.
    Returns a tuple of (repository_name, repository_data, latest_version) or None if invalid.
    """
    url = url.strip()
    
    # 1. Spigot
    spigot_match = re.search(r'spigotmc\.org/resources/.*?\.(\d+)', url)
    if spigot_match:
        plugin_id = spigot_match.group(1)
        api_url = f"https://api.spiget.org/v2/resources/{plugin_id}/versions/latest"
        response = api_do_request(api_url)
        if response and isinstance(response, dict) and "name" in response:
            return "spigot", [int(plugin_id)], str(response["name"])
        else:
            rich_print_error(f"Error: Could not verify Spigot plugin with ID {plugin_id}.")
            return None

    # 2. Modrinth
    modrinth_match = re.search(r'modrinth\.com/(?:plugin|project)/([^/]+)', url)
    if modrinth_match:
        project_id = modrinth_match.group(1)
        # Fetch project to get ID and latest version
        api_url = f"https://api.modrinth.com/v2/project/{project_id}"
        response = api_do_request(api_url)
        if response and isinstance(response, dict) and "id" in response:
            real_id = response["id"]
            # Fetch latest version
            version_url = f"https://api.modrinth.com/v2/project/{real_id}/version"
            version_response = api_do_request(version_url)
            latest_v = "Unknown"
            if version_response and isinstance(version_response, list) and len(version_response) > 0:
                latest_v = version_response[0].get("version_number", "Unknown")
            return "modrinth", [real_id, True], latest_v
        else:
            rich_print_error(f"Error: Could not verify Modrinth project '{project_id}'.")
            return None

    # 3. GitHub
    github_match = re.search(r'github\.com/([^/]+/[^/]+)', url)
    if github_match:
        repo = github_match.group(1)
        repo = re.sub(r'/.*$', '', repo, count=1) if len(repo.split('/')) > 2 else repo
        
        # Try latest release first
        api_url = f"https://api.github.com/repos/{repo}/releases/latest"
        response = api_do_request(api_url)
        if response and isinstance(response, dict) and "tag_name" in response:
            return "github", [repo], str(response["tag_name"])
        
        # Fallback to latest tag if no releases found
        api_url = f"https://api.github.com/repos/{repo}/tags"
        response = api_do_request(api_url)
        if response and isinstance(response, list) and len(response) > 0:
            return "github", [repo], str(response[0]["name"])
            
        rich_print_error(f"Error: Could not verify GitHub repository '{repo}' or find any releases/tags.")
        return None

    # 4. Custom Direct Download
    if url.startswith("http://") or url.startswith("https://"):
        try:
            head_req = requests.head(url, timeout=5, allow_redirects=True)
            if head_req.status_code == 200:
                # Try to extract version from filename if possible
                filename = url.split('/')[-1]
                version_match = re.search(r'[\d.]+', filename)
                latest_v = version_match.group() if version_match else "Unknown"
                return "custom", [url], latest_v
            else:
                rich_print_error(f"Error: Direct URL returned status code {head_req.status_code}.")
                return None
        except requests.exceptions.RequestException as e:
            rich_print_error(f"Error validating direct URL: {e}")
            return None
            
    rich_print_error("Error: URL format not recognized.")
    return None
