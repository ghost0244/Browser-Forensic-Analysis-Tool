"""
Unified schema definitions for normalized browser artifacts.
"""

import base64
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class HistoryEntry:
    """Normalized history entry."""
    url: str
    title: Optional[str] = None
    visit_count: int = 1
    last_visit_time: Optional[datetime] = None
    browser: Optional[str] = None
    profile: Optional[str] = None


@dataclass
class CookieEntry:
    """Normalized cookie entry."""
    name: str
    value: str
    domain: str
    path: str = "/"
    expires: Optional[datetime] = None
    secure: bool = False
    http_only: bool = False
    same_site: Optional[str] = None
    browser: Optional[str] = None
    profile: Optional[str] = None


@dataclass
class LoginEntry:
    """Normalized login entry."""
    origin_url: str
    username: str
    password: Optional[str] = None  # Only populated if decryption enabled
    password_encrypted: Optional[bytes] = None
    date_created: Optional[datetime] = None
    date_last_used: Optional[datetime] = None
    browser: Optional[str] = None
    profile: Optional[str] = None


@dataclass
class DownloadEntry:
    """Normalized download entry."""
    url: str
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    total_bytes: Optional[int] = None
    received_bytes: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    state: Optional[str] = None  # e.g., "complete", "in_progress", "interrupted"
    browser: Optional[str] = None
    profile: Optional[str] = None


@dataclass
class ExtensionEntry:
    """Normalized extension entry."""
    id: str
    name: str
    version: Optional[str] = None
    description: Optional[str] = None
    enabled: bool = True
    install_date: Optional[datetime] = None
    update_date: Optional[datetime] = None
    browser: Optional[str] = None
    profile: Optional[str] = None


@dataclass
class BrowserArtifacts:
    """Container for all artifacts from a browser profile."""
    browser: str
    profile: str
    history: List[HistoryEntry] = field(default_factory=list)
    cookies: List[CookieEntry] = field(default_factory=list)
    logins: List[LoginEntry] = field(default_factory=list)
    downloads: List[DownloadEntry] = field(default_factory=list)
    extensions: List[ExtensionEntry] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        def serialize_datetime(dt):
            return dt.isoformat() if dt else None
        
        return {
            "browser": self.browser,
            "profile": self.profile,
            "history": [
                {
                    "url": h.url,
                    "title": h.title,
                    "visit_count": h.visit_count,
                    "last_visit_time": serialize_datetime(h.last_visit_time),
                    "browser": h.browser,
                    "profile": h.profile
                }
                for h in self.history
            ],
            "cookies": [
                {
                    "name": c.name,
                    "value": c.value,
                    "domain": c.domain,
                    "path": c.path,
                    "expires": serialize_datetime(c.expires),
                    "secure": c.secure,
                    "http_only": c.http_only,
                    "same_site": c.same_site,
                    "browser": c.browser,
                    "profile": c.profile
                }
                for c in self.cookies
            ],
            "logins": [
                {
                    "origin_url": l.origin_url,
                    "username": l.username,
                    "password": l.password,
                    "password_encrypted": base64.b64encode(l.password_encrypted).decode('utf-8') if l.password_encrypted else None,
                    "date_created": serialize_datetime(l.date_created),
                    "date_last_used": serialize_datetime(l.date_last_used),
                    "browser": l.browser,
                    "profile": l.profile
                }
                for l in self.logins
            ],
            "downloads": [
                {
                    "url": d.url,
                    "file_path": d.file_path,
                    "file_name": d.file_name,
                    "total_bytes": d.total_bytes,
                    "received_bytes": d.received_bytes,
                    "start_time": serialize_datetime(d.start_time),
                    "end_time": serialize_datetime(d.end_time),
                    "state": d.state,
                    "browser": d.browser,
                    "profile": d.profile
                }
                for d in self.downloads
            ],
            "extensions": [
                {
                    "id": e.id,
                    "name": e.name,
                    "version": e.version,
                    "description": e.description,
                    "enabled": e.enabled,
                    "install_date": serialize_datetime(e.install_date),
                    "update_date": serialize_datetime(e.update_date),
                    "browser": e.browser,
                    "profile": e.profile
                }
                for e in self.extensions
            ]
        }

