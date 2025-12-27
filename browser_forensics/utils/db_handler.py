"""
Database handling utilities for copying locked databases.
"""

import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def copy_locked_db(source_path: Path, temp_dir: Optional[Path] = None) -> Optional[Path]:
    """
    Copy a potentially locked database file to a temporary location.
    
    Args:
        source_path: Path to the source database file
        temp_dir: Optional temporary directory. If None, uses system temp dir.
        
    Returns:
        Path to the copied database file, or None if copy failed
    """
    if not source_path.exists():
        logger.warning(f"Database file not found: {source_path}")
        return None
    
    try:
        if temp_dir is None:
            temp_dir = Path(tempfile.gettempdir()) / "browser_forensics"
        else:
            temp_dir = Path(temp_dir)
        
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Create a unique temporary file name
        temp_file = temp_dir / f"{source_path.stem}_{os.getpid()}_{source_path.suffix}"
        
        # Try to copy the file
        shutil.copy2(source_path, temp_file)
        
        logger.debug(f"Copied database from {source_path} to {temp_file}")
        return temp_file
        
    except PermissionError:
        logger.error(f"Permission denied when copying {source_path}")
        return None
    except Exception as e:
        logger.error(f"Error copying database {source_path}: {e}")
        return None


def cleanup_temp_file(file_path: Path) -> None:
    """
    Clean up a temporary file.
    
    Args:
        file_path: Path to the temporary file to delete
    """
    try:
        if file_path.exists():
            file_path.unlink()
            logger.debug(f"Cleaned up temporary file: {file_path}")
    except Exception as e:
        logger.warning(f"Failed to clean up temporary file {file_path}: {e}")

