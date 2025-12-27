"""
Firefox browser artifact collector.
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
from ..utils.decrypt import decrypt_password

logger = logging.getLogger(__name__)


class FirefoxCollector(BaseCollector):
    """Collector for Firefox browser artifacts."""
    
    def collect_all(self) -> BrowserArtifacts:
        """Collect all Firefox artifacts."""
        artifacts = BrowserArtifacts(
            browser="firefox",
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
        places_db = self.profile_path / "places.sqlite"
        if not places_db.exists():
            logger.warning(f"Places database not found: {places_db}")
            return []
        
        query = """
            SELECT p.url, p.title, p.visit_count, p.last_visit_date
            FROM moz_places p
            WHERE p.url IS NOT NULL
            ORDER BY p.last_visit_date DESC
        """
        
        results = self._execute_query(places_db, query)
        history = []
        
        for row in results:
            try:
                last_visit = None
                if row["last_visit_date"]:
                    # Firefox uses microseconds since epoch
                    last_visit = datetime.fromtimestamp(row["last_visit_date"] / 1000000.0)
                
                history.append(HistoryEntry(
                    url=row["url"],
                    title=row["title"],
                    visit_count=row["visit_count"] or 1,
                    last_visit_time=last_visit,
                    browser="firefox",
                    profile=self.profile_name
                ))
            except Exception as e:
                logger.error(f"Error processing history entry: {e}")
                continue
        
        return history
    
    def collect_cookies(self) -> List[CookieEntry]:
        """Collect cookies."""
        cookies_db = self.profile_path / "cookies.sqlite"
        if not cookies_db.exists():
            logger.warning(f"Cookies database not found: {cookies_db}")
            return []
        
        query = """
            SELECT name, value, host, path, expiry, isSecure, isHttpOnly, sameSite
            FROM moz_cookies
        """
        
        results = self._execute_query(cookies_db, query)
        cookies = []
        
        for row in results:
            try:
                expires = None
                if row["expiry"]:
                    expiry_value = row["expiry"]
                    # Firefox expiry is Unix timestamp in seconds
                    # Validate it's a reasonable timestamp (between 1970 and 2100)
                    if expiry_value > 0 and expiry_value < 4102444800:  # Jan 1, 2100
                        try:
                            expires = datetime.fromtimestamp(expiry_value)
                        except (ValueError, OSError, OverflowError):
                            # Invalid timestamp, skip expiry
                            pass
                
                same_site_map = {0: "None", 1: "Lax", 2: "Strict"}
                same_site_value = row["sameSite"] if "sameSite" in row.keys() else 0
                same_site = same_site_map.get(same_site_value, "None")
                
                cookies.append(CookieEntry(
                    name=row["name"],
                    value=row["value"],
                    domain=row["host"],
                    path=row["path"] or "/",
                    expires=expires,
                    secure=bool(row["isSecure"]),
                    http_only=bool(row["isHttpOnly"]),
                    same_site=same_site,
                    browser="firefox",
                    profile=self.profile_name
                ))
            except Exception as e:
                logger.error(f"Error processing cookie entry: {e}")
                continue
        
        return cookies
    
    def collect_logins(self) -> List[LoginEntry]:
        """Collect saved passwords."""
        logins_json = self.profile_path / "logins.json"
        if not logins_json.exists():
            logger.warning(f"Logins file not found: {logins_json}")
            return []
        
        logins = []
        
        try:
            with open(logins_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logins_data = data.get("logins", [])
            
            for login_data in logins_data:
                try:
                    password = None
                    password_encrypted = None
                    
                    if "encryptedPassword" in login_data:
                        password_encrypted = login_data["encryptedPassword"].encode()
                        if self.decrypt_enabled:
                            password = decrypt_password(
                                password_encrypted,
                                decrypt_enabled=True
                            )
                    
                    date_created = None
                    if "timeCreated" in login_data:
                        date_created = datetime.fromtimestamp(login_data["timeCreated"] / 1000.0)
                    
                    date_last_used = None
                    if "timeLastUsed" in login_data:
                        date_last_used = datetime.fromtimestamp(login_data["timeLastUsed"] / 1000.0)
                    
                    logins.append(LoginEntry(
                        origin_url=login_data.get("hostname", ""),
                        username=login_data.get("username", ""),
                        password=password,
                        password_encrypted=password_encrypted,
                        date_created=date_created,
                        date_last_used=date_last_used,
                        browser="firefox",
                        profile=self.profile_name
                    ))
                except Exception as e:
                    logger.error(f"Error processing login entry: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error reading logins.json: {e}")
        
        return logins
    
    def collect_downloads(self) -> List[DownloadEntry]:
        """Collect download history."""
        downloads = []
        
        # Check downloads.json first (modern Firefox)
        downloads_json = self.profile_path / "downloads.json"
        if downloads_json.exists():
            try:
                with open(downloads_json, 'r', encoding='utf-8') as f:
                    downloads_data = json.load(f)
                
                for dl_data in downloads_data.get("list", []):
                    try:
                        file_path = dl_data.get("path", "")
                        file_name = Path(file_path).name if file_path else None
                        
                        start_time = None
                        if "startTime" in dl_data:
                            start_time = datetime.fromtimestamp(dl_data["startTime"] / 1000.0)
                        
                        end_time = None
                        if "endTime" in dl_data:
                            end_time = datetime.fromtimestamp(dl_data["endTime"] / 1000.0)
                        
                        state = "complete" if dl_data.get("state", 0) == 0 else "in_progress"
                        
                        downloads.append(DownloadEntry(
                            url=dl_data.get("url", ""),
                            file_path=file_path,
                            file_name=file_name,
                            total_bytes=dl_data.get("fileSize"),
                            received_bytes=dl_data.get("fileSize"),
                            start_time=start_time,
                            end_time=end_time,
                            state=state,
                            browser="firefox",
                            profile=self.profile_name
                        ))
                    except Exception as e:
                        logger.error(f"Error processing download entry: {e}")
                        continue
            except Exception as e:
                logger.error(f"Error reading downloads.json: {e}")
        
        return downloads
    
    def collect_extensions(self) -> List[ExtensionEntry]:
        """Collect installed extensions."""
        extensions_file = self.profile_path / "extensions.json"
        if not extensions_file.exists():
            logger.warning(f"Extensions file not found: {extensions_file}")
            return []
        
        extensions = []
        
        try:
            with open(extensions_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            addons = data.get("addons", [])
            
            for addon in addons:
                try:
                    install_date = None
                    if "installDate" in addon:
                        install_date = datetime.fromtimestamp(addon["installDate"] / 1000.0)
                    
                    update_date = None
                    if "updateDate" in addon:
                        update_date = datetime.fromtimestamp(addon["updateDate"] / 1000.0)
                    
                    extensions.append(ExtensionEntry(
                        id=addon.get("id", ""),
                        name=addon.get("name", ""),
                        version=addon.get("version"),
                        description=addon.get("description"),
                        enabled=addon.get("active", True),
                        install_date=install_date,
                        update_date=update_date,
                        browser="firefox",
                        profile=self.profile_name
                    ))
                except Exception as e:
                    logger.error(f"Error processing extension entry: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error reading extensions.json: {e}")
        
        return extensions

