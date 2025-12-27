"""
JSON reporter for browser forensics results.
"""

import json
import logging
from pathlib import Path
from typing import List

from ..utils.schema import BrowserArtifacts

logger = logging.getLogger(__name__)


def export_json(artifacts: List[BrowserArtifacts], output_path: Path) -> bool:
    """
    Export artifacts to JSON file.
    
    Args:
        artifacts: List of BrowserArtifacts objects
        output_path: Path to output JSON file
        
    Returns:
        True if successful, False otherwise
    """
    try:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert all artifacts to dictionaries
        data = {
            "metadata": {
                "total_profiles": len(artifacts),
                "total_history": sum(len(a.history) for a in artifacts),
                "total_cookies": sum(len(a.cookies) for a in artifacts),
                "total_logins": sum(len(a.logins) for a in artifacts),
                "total_downloads": sum(len(a.downloads) for a in artifacts),
                "total_extensions": sum(len(a.extensions) for a in artifacts)
            },
            "artifacts": [a.to_dict() for a in artifacts]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Exported JSON report to {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error exporting JSON report: {e}")
        return False

