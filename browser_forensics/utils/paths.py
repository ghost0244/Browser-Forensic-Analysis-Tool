"""
Platform-specific path utilities for locating browser profiles.
"""

import platform
import os
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Platform detection
SYSTEM = platform.system()
IS_WINDOWS = SYSTEM == "Windows"
IS_MACOS = SYSTEM == "Darwin"
IS_LINUX = SYSTEM == "Linux"


def get_chrome_profiles() -> List[Path]:
    """
    Get Chrome profile directories.
    
    Returns:
        List of Chrome profile paths
    """
    profiles = []
    
    if IS_WINDOWS:
        base_path = Path(os.environ.get("LOCALAPPDATA", "")) / "Google" / "Chrome" / "User Data"
    elif IS_MACOS:
        base_path = Path.home() / "Library" / "Application Support" / "Google" / "Chrome"
    elif IS_LINUX:
        base_path = Path.home() / ".config" / "google-chrome"
    else:
        return profiles
    
    if base_path.exists():
        # Default profile
        default_profile = base_path / "Default"
        if default_profile.exists():
            profiles.append(default_profile)
        
        # Other profiles
        for profile_dir in base_path.iterdir():
            if profile_dir.is_dir() and profile_dir.name.startswith("Profile"):
                profiles.append(profile_dir)
    
    return profiles


def get_edge_profiles() -> List[Path]:
    """
    Get Edge (Chromium) profile directories.
    
    Returns:
        List of Edge profile paths
    """
    profiles = []
    
    if IS_WINDOWS:
        base_path = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Edge" / "User Data"
    elif IS_MACOS:
        base_path = Path.home() / "Library" / "Application Support" / "Microsoft Edge"
    elif IS_LINUX:
        base_path = Path.home() / ".config" / "microsoft-edge"
    else:
        return profiles
    
    if base_path.exists():
        # Default profile
        default_profile = base_path / "Default"
        if default_profile.exists():
            profiles.append(default_profile)
        
        # Other profiles
        for profile_dir in base_path.iterdir():
            if profile_dir.is_dir() and profile_dir.name.startswith("Profile"):
                profiles.append(profile_dir)
    
    return profiles


def get_firefox_profiles() -> List[Path]:
    """
    Get Firefox profile directories.
    Reads profiles.ini to find all profiles, including relative paths.
    
    Returns:
        List of Firefox profile paths
    """
    profiles = []
    
    if IS_WINDOWS:
        firefox_base = Path(os.environ.get("APPDATA", "")) / "Mozilla" / "Firefox"
        profiles_dir = firefox_base / "Profiles"
    elif IS_MACOS:
        firefox_base = Path.home() / "Library" / "Application Support" / "Firefox"
        profiles_dir = firefox_base / "Profiles"
    elif IS_LINUX:
        firefox_base = Path.home() / ".mozilla" / "firefox"
        profiles_dir = firefox_base
    else:
        return profiles
    
    # First, try reading profiles.ini to get all profiles
    profiles_ini = firefox_base / "profiles.ini"
    if profiles_ini.exists():
        try:
            with open(profiles_ini, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse profiles.ini to find profile paths
            current_profile = {}
            for line in content.split('\n'):
                line = line.strip()
                if line.startswith('[Profile'):
                    if current_profile and 'Path' in current_profile:
                        # Resolve profile path
                        if current_profile.get('IsRelative', '1') == '1':
                            profile_path = profiles_dir / current_profile['Path']
                        else:
                            profile_path = Path(current_profile['Path'])
                        
                        if profile_path.exists():
                            profiles.append(profile_path)
                    current_profile = {}
                elif '=' in line:
                    key, value = line.split('=', 1)
                    current_profile[key.strip()] = value.strip()
            
            # Don't forget the last profile
            if current_profile and 'Path' in current_profile:
                if current_profile.get('IsRelative', '1') == '1':
                    profile_path = profiles_dir / current_profile['Path']
                else:
                    profile_path = Path(current_profile['Path'])
                
                if profile_path.exists():
                    profiles.append(profile_path)
        except Exception as e:
            logger = logging.getLogger(__name__)
            logger.debug(f"Error reading profiles.ini: {e}")
    
    # Fallback: if profiles.ini doesn't exist or parsing failed, check Profiles directory
    if not profiles and profiles_dir.exists():
        for profile_dir in profiles_dir.iterdir():
            if profile_dir.is_dir() and not profile_dir.name.startswith('.'):
                profiles.append(profile_dir)
    
    return profiles


def get_browser_profiles(browser: str) -> List[Path]:
    """
    Get profile directories for a specific browser.
    
    Args:
        browser: Browser name ('chrome', 'edge', 'firefox')
        
    Returns:
        List of profile paths
    """
    browser = browser.lower()
    
    if browser == "chrome":
        return get_chrome_profiles()
    elif browser == "edge":
        return get_edge_profiles()
    elif browser == "firefox":
        return get_firefox_profiles()
    else:
        return []

