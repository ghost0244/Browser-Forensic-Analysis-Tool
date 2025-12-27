"""
Base collector classes for browser artifacts.
"""

import sqlite3
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timedelta

from ..utils.db_handler import copy_locked_db, cleanup_temp_file
from ..utils.schema import (
    HistoryEntry, CookieEntry, LoginEntry, DownloadEntry, ExtensionEntry,
    BrowserArtifacts
)

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """Base class for browser collectors."""
    
    def __init__(self, profile_path: Path, decrypt_enabled: bool = False):
        """
        Initialize collector.
        
        Args:
            profile_path: Path to browser profile directory
            decrypt_enabled: Whether to attempt password decryption
        """
        self.profile_path = Path(profile_path)
        self.decrypt_enabled = decrypt_enabled
        self.browser_name = self.__class__.__name__.replace("Collector", "").lower()
        self.profile_name = self.profile_path.name
    
    @abstractmethod
    def collect_all(self) -> BrowserArtifacts:
        """Collect all artifacts from the browser profile."""
        pass
    
    def _execute_query(self, db_path: Path, query: str, params: tuple = ()) -> List[tuple]:
        """
        Execute a SQL query on a database file.
        
        Args:
            db_path: Path to the database file
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result rows
        """
        temp_db = None
        try:
            # Try to copy the database if it's locked
            temp_db = copy_locked_db(db_path)
            db_to_use = temp_db if temp_db else db_path
            
            if not db_to_use or not db_to_use.exists():
                logger.warning(f"Database not found: {db_path}")
                return []
            
            conn = sqlite3.connect(str(db_to_use))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            results = cursor.fetchall()
            conn.close()
            
            return results
            
        except sqlite3.Error as e:
            logger.error(f"SQLite error querying {db_path}: {e}")
            return []
        except Exception as e:
            logger.error(f"Error querying {db_path}: {e}")
            return []
        finally:
            if temp_db:
                cleanup_temp_file(temp_db)
    
    def _timestamp_to_datetime(self, timestamp: int, epoch: str = "chrome") -> Optional[datetime]:
        """
        Convert browser timestamp to datetime.
        
        Args:
            timestamp: Browser timestamp
            epoch: Epoch type ('chrome' for Chromium, 'unix' for Unix timestamp)
            
        Returns:
            Datetime object or None
        """
        try:
            if epoch == "chrome":
                # Chrome uses microseconds since 1601-01-01
                # Convert microseconds to seconds
                chrome_epoch = datetime(1601, 1, 1)
                seconds = timestamp / 1000000.0
                return chrome_epoch + timedelta(seconds=seconds)
            else:
                # Unix timestamp (seconds since 1970-01-01)
                return datetime.fromtimestamp(timestamp)
        except (ValueError, OSError, OverflowError, TypeError):
            return None

