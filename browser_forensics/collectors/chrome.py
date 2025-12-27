"""
Chrome browser artifact collector.
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Optional

from .base import BaseCollector
from ..utils.schema import (
    HistoryEntry, CookieEntry, LoginEntry, DownloadEntry, ExtensionEntry,
    BrowserArtifacts
)
from ..utils.decrypt import decrypt_password, get_chrome_master_key

logger = logging.getLogger(__name__)


class ChromeCollector(BaseCollector):
    """Collector for Chrome browser artifacts."""
    
    def collect_all(self) -> BrowserArtifacts:
        """Collect all Chrome artifacts."""
        artifacts = BrowserArtifacts(
            browser="chrome",
            profile=self.profile_name
        )
        
        artifacts.history = self.collect_history()
        artifacts.cookies = self.collect_cookies()
        artifacts.logins = self.collect_logins()
        artifacts.downloads = self.collect_downloads()
        artifacts.extensions = self.collect_extensions()
        
        return artifacts
    
    def collect_history(self) -> List[HistoryEntry]:
        """Collect browsing history."""
        history_db = self.profile_path / "History"
        if not history_db.exists():
            logger.warning(f"History database not found: {history_db}")
            return []
        
        query = """
            SELECT url, title, visit_count, last_visit_time
            FROM urls
            ORDER BY last_visit_time DESC
        """
        
        results = self._execute_query(history_db, query)
        history = []
        
        for row in results:
            try:
                history.append(HistoryEntry(
                    url=row["url"],
                    title=row["title"],
                    visit_count=row["visit_count"],
                    last_visit_time=self._timestamp_to_datetime(row["last_visit_time"]),
                    browser="chrome",
                    profile=self.profile_name
                ))
            except Exception as e:
                logger.error(f"Error processing history entry: {e}")
                continue
        
        return history
    
    def collect_cookies(self) -> List[CookieEntry]:
        """Collect cookies."""
        cookies_db = self.profile_path / "Cookies"
        if not cookies_db.exists():
            logger.warning(f"Cookies database not found: {cookies_db}")
            return []
        
        query = """
            SELECT name, value, host_key, path, expires_utc, is_secure, is_httponly, samesite
            FROM cookies
        """
        
        results = self._execute_query(cookies_db, query)
        cookies = []
        
        for row in results:
            try:
                expires = None
                if row["expires_utc"]:
                    expires = self._timestamp_to_datetime(row["expires_utc"])
                
                same_site = None
                if row["samesite"] is not None:
                    same_site_map = {0: "None", 1: "Lax", 2: "Strict"}
                    same_site = same_site_map.get(row["samesite"], "None")
                
                cookies.append(CookieEntry(
                    name=row["name"],
                    value=row["value"],
                    domain=row["host_key"],
                    path=row["path"] or "/",
                    expires=expires,
                    secure=bool(row["is_secure"]),
                    http_only=bool(row["is_httponly"]),
                    same_site=same_site,
                    browser="chrome",
                    profile=self.profile_name
                ))
            except Exception as e:
                logger.error(f"Error processing cookie entry: {e}")
                continue
        
        return cookies
    
    def collect_logins(self) -> List[LoginEntry]:
        """Collect saved passwords."""
        login_db = self.profile_path / "Login Data"
        if not login_db.exists():
            logger.warning(f"Login database not found: {login_db}")
            return []
        
        query = """
            SELECT origin_url, username_value, password_value, date_created, date_last_used
            FROM logins
        """
        
        results = self._execute_query(login_db, query)
        logins = []
        
        # Get master key for Chrome 80+ decryption
        master_key = None
        if self.decrypt_enabled:
            master_key = get_chrome_master_key(self.profile_path)
        
        for row in results:
            try:
                password = None
                password_encrypted = None
                
                if row["password_value"]:
                    password_encrypted = row["password_value"]
                    if self.decrypt_enabled:
                        password = decrypt_password(
                            row["password_value"],
                            master_key=master_key,
                            decrypt_enabled=True
                        )
                
                logins.append(LoginEntry(
                    origin_url=row["origin_url"],
                    username=row["username_value"] or "",
                    password=password,
                    password_encrypted=password_encrypted,
                    date_created=self._timestamp_to_datetime(row["date_created"]) if row["date_created"] else None,
                    date_last_used=self._timestamp_to_datetime(row["date_last_used"]) if row["date_last_used"] else None,
                    browser="chrome",
                    profile=self.profile_name
                ))
            except Exception as e:
                logger.error(f"Error processing login entry: {e}")
                continue
        
        return logins
    
    def collect_downloads(self) -> List[DownloadEntry]:
        """Collect download history."""
        history_db = self.profile_path / "History"
        if not history_db.exists():
            logger.warning(f"History database not found: {history_db}")
            return []
        
        query = """
            SELECT referrer, current_path, target_path, tab_url, total_bytes, received_bytes,
                   start_time, end_time, state, site_url
            FROM downloads
        """
        
        results = self._execute_query(history_db, query)
        downloads = []
        
        for row in results:
            try:
                # Get download URL - prefer referrer, then tab_url, then site_url
                download_url = row["referrer"] if row["referrer"] else (row["tab_url"] if row["tab_url"] else (row["site_url"] if row["site_url"] else ""))
                
                # Get file path - prefer current_path, then target_path
                file_path = row["current_path"] if row["current_path"] else (row["target_path"] if row["target_path"] else "")
                file_name = Path(file_path).name if file_path else None
                
                state_map = {
                    0: "in_progress",
                    1: "complete",
                    2: "cancelled",
                    3: "interrupted"
                }
                state = state_map.get(row["state"], "unknown")
                
                downloads.append(DownloadEntry(
                    url=download_url,
                    file_path=file_path,
                    file_name=file_name,
                    total_bytes=row["total_bytes"],
                    received_bytes=row["received_bytes"],
                    start_time=self._timestamp_to_datetime(row["start_time"]) if row["start_time"] else None,
                    end_time=self._timestamp_to_datetime(row["end_time"]) if row["end_time"] else None,
                    state=state,
                    browser="chrome",
                    profile=self.profile_name
                ))
            except Exception as e:
                logger.error(f"Error processing download entry: {e}")
                continue
        
        return downloads
    
    def collect_extensions(self) -> List[ExtensionEntry]:
        """Collect installed extensions."""
        extensions_file = self.profile_path / "Extensions"
        if not extensions_file.exists():
            logger.warning(f"Extensions directory not found: {extensions_file}")
            return []
        
        extensions = []
        
        # Iterate through extension directories
        for ext_dir in extensions_file.iterdir():
            if not ext_dir.is_dir():
                continue
            
            ext_id = ext_dir.name
            
            # Look for manifest.json in version directories
            for version_dir in ext_dir.iterdir():
                if not version_dir.is_dir():
                    continue
                
                manifest_path = version_dir / "manifest.json"
                if manifest_path.exists():
                    try:
                        with open(manifest_path, 'r', encoding='utf-8') as f:
                            manifest = json.load(f)
                        
                        # Check for preferences file to get install date
                        install_date = None
                        prefs_path = self.profile_path / "Preferences"
                        if prefs_path.exists():
                            try:
                                with open(prefs_path, 'r', encoding='utf-8') as pf:
                                    prefs = json.load(pf)
                                
                                ext_prefs = prefs.get("extensions", {}).get("settings", {}).get(ext_id, {})
                                install_time = ext_prefs.get("install_time")
                                if install_time:
                                    install_date = datetime.fromtimestamp(install_time)
                            except Exception:
                                pass
                        
                        extensions.append(ExtensionEntry(
                            id=ext_id,
                            name=manifest.get("name", ext_id),
                            version=manifest.get("version"),
                            description=manifest.get("description"),
                            enabled=True,  # Would need to check preferences for actual state
                            install_date=install_date,
                            browser="chrome",
                            profile=self.profile_name
                        ))
                        break  # Only process first version found
                    except Exception as e:
                        logger.error(f"Error processing extension {ext_id}: {e}")
                        continue
        
        return extensions

