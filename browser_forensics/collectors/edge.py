"""
Edge (Chromium) browser artifact collector.
"""

import logging
from pathlib import Path

from .chrome import ChromeCollector
from ..utils.schema import BrowserArtifacts
from ..utils.decrypt import get_chrome_master_key

logger = logging.getLogger(__name__)


class EdgeCollector(ChromeCollector):
    """Collector for Edge (Chromium) browser artifacts."""
    
    def __init__(self, profile_path: Path, decrypt_enabled: bool = False):
        """Initialize Edge collector."""
        super().__init__(profile_path, decrypt_enabled)
        self.browser_name = "edge"
    
    def collect_all(self) -> BrowserArtifacts:
        """Collect all Edge artifacts."""
        artifacts = super().collect_all()
        artifacts.browser = "edge"
        
        # Update browser name in all entries
        for entry in artifacts.history:
            entry.browser = "edge"
        for entry in artifacts.cookies:
            entry.browser = "edge"
        for entry in artifacts.logins:
            entry.browser = "edge"
        for entry in artifacts.downloads:
            entry.browser = "edge"
        for entry in artifacts.extensions:
            entry.browser = "edge"
        
        return artifacts

