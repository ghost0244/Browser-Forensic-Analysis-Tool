"""
Platform-specific decryption utilities for browser passwords.
"""

import platform
import logging
import base64
import json
from typing import Optional
from pathlib import Path

logger = logging.getLogger(__name__)


def get_decrypt_function():
    """
    Get the appropriate decryption function for the current platform.
    
    Returns:
        Decryption function or None if not available
    """
    system = platform.system()
    
    if system == "Windows":
        return _decrypt_windows
    elif system == "Darwin":  # macOS
        return _decrypt_macos
    elif system == "Linux":
        return _decrypt_linux
    else:
        logger.warning(f"Unsupported platform: {system}")
        return None


def _decrypt_windows(password_data: bytes, master_key: Optional[bytes] = None) -> Optional[str]:
    """
    Decrypt password on Windows using Windows DPAPI.
    For Chrome 80+, uses AES-256-GCM with master key if provided.
    
    Args:
        password_data: Encrypted password data
        master_key: Optional master key (for Chrome 80+)
        
    Returns:
        Decrypted password string or None if decryption fails
    """
    try:
        import win32crypt
        
        if not password_data or len(password_data) == 0:
            return None
        
        # Chrome 80+ uses AES-256-GCM encryption with master key
        if master_key and len(password_data) > 3:
            # Check if it's Chrome 80+ format (starts with v10 or v11)
            # Also check for v20 which is another variant
            if password_data[:3] in [b'v10', b'v11', b'v20']:
                result = _decrypt_chrome_aes(password_data, master_key)
                if result:
                    return result
        
        # Try direct DPAPI decryption (Chrome < 80 or Edge)
        try:
            password = win32crypt.CryptUnprotectData(password_data, None, None, None, 0)[1]
            return password.decode('utf-8')
        except Exception as dpapi_error:
            # If direct DPAPI fails, it might be Chrome 80+ without master key
            # or the master key decryption failed
            logger.debug(f"DPAPI decryption failed, might be Chrome 80+ format: {dpapi_error}")
            return None
            
    except ImportError:
        logger.warning("pywin32 not installed. Windows decryption unavailable.")
        return None
    except Exception as e:
        logger.debug(f"Windows decryption failed: {e}")
        return None


def _decrypt_chrome_aes(password_data: bytes, master_key: bytes) -> Optional[str]:
    """
    Decrypt Chrome 80+ password using AES-256-GCM.
    
    Args:
        password_data: Encrypted password data (v10/v11/v20 format)
        master_key: Decrypted master key
        
    Returns:
        Decrypted password string or None if decryption fails
    """
    try:
        from Crypto.Cipher import AES
        
        # Chrome 80+ format: v10/v11/v20 + nonce (12 bytes) + ciphertext + tag (16 bytes)
        if len(password_data) < 15:
            return None
        
        version = password_data[:3]
        if version not in [b'v10', b'v11', b'v20']:
            return None
        
        # Extract components
        nonce = password_data[3:15]  # 12 bytes nonce
        ciphertext = password_data[15:-16]  # Everything except last 16 bytes (tag)
        tag = password_data[-16:]  # Last 16 bytes (authentication tag)
        
        # Create cipher
        cipher = AES.new(master_key, AES.MODE_GCM, nonce=nonce)
        
        # Decrypt
        try:
            decrypted = cipher.decrypt_and_verify(ciphertext, tag)
            return decrypted.decode('utf-8')
        except Exception as decrypt_error:
            logger.debug(f"AES-GCM decryption failed: {decrypt_error}")
            return None
            
    except ImportError:
        logger.warning("pycryptodome not installed. Chrome 80+ decryption unavailable.")
        return None
    except Exception as e:
        logger.debug(f"Chrome AES decryption failed: {e}")
        return None


def get_chrome_master_key(profile_path: Path) -> Optional[bytes]:
    """
    Get and decrypt Chrome master key from Local State file.
    
    Args:
        profile_path: Path to Chrome profile directory
        
    Returns:
        Decrypted master key bytes or None if unavailable
    """
    try:
        import win32crypt
        
        # Local State is in the parent directory (User Data)
        local_state_path = profile_path.parent / "Local State"
        if not local_state_path.exists():
            logger.debug(f"Local State file not found: {local_state_path}")
            return None
        
        # Read Local State JSON
        with open(local_state_path, 'r', encoding='utf-8') as f:
            local_state = json.load(f)
        
        # Get encrypted master key
        os_crypt = local_state.get("os_crypt", {})
        encrypted_key = os_crypt.get("encrypted_key")
        if not encrypted_key:
            logger.debug("No encrypted_key found in Local State")
            return None
        
        # Decode base64
        try:
            encrypted_key_bytes = base64.b64decode(encrypted_key)
        except Exception as e:
            logger.debug(f"Failed to decode master key base64: {e}")
            return None
        
        # Remove "DPAPI" prefix (5 bytes)
        if encrypted_key_bytes[:5] != b'DPAPI':
            logger.debug("Master key doesn't start with DPAPI prefix")
            return None
        
        encrypted_key_bytes = encrypted_key_bytes[5:]
        
        # Decrypt using DPAPI
        try:
            master_key = win32crypt.CryptUnprotectData(encrypted_key_bytes, None, None, None, 0)[1]
            logger.debug(f"Successfully extracted Chrome master key (length: {len(master_key)})")
            return master_key
        except Exception as e:
            logger.debug(f"Failed to decrypt master key with DPAPI: {e}")
            return None
        
    except Exception as e:
        logger.debug(f"Failed to get Chrome master key: {e}")
        return None


def _decrypt_macos(password_data: bytes, master_key: Optional[bytes] = None) -> Optional[str]:
    """
    Decrypt password on macOS using Keychain.
    
    Args:
        password_data: Encrypted password data
        master_key: Optional master key
        
    Returns:
        Decrypted password string or None if decryption fails
    """
    try:
        # macOS uses Keychain, which requires different handling
        # This is a simplified version - full implementation would use Security framework
        logger.warning("macOS decryption requires additional setup (Keychain access)")
        return None
    except Exception as e:
        logger.error(f"macOS decryption failed: {e}")
        return None


def _decrypt_linux(password_data: bytes, master_key: Optional[bytes] = None) -> Optional[str]:
    """
    Decrypt password on Linux using libsecret or kwallet.
    
    Args:
        password_data: Encrypted password data
        master_key: Optional master key
        
    Returns:
        Decrypted password string or None if decryption fails
    """
    try:
        # Linux decryption typically requires libsecret
        logger.warning("Linux decryption requires libsecret setup")
        return None
    except Exception as e:
        logger.error(f"Linux decryption failed: {e}")
        return None


def decrypt_password(password_data: bytes, master_key: Optional[bytes] = None, 
                    decrypt_enabled: bool = False) -> Optional[str]:
    """
    Decrypt a password using platform-specific methods.
    
    Args:
        password_data: Encrypted password data
        master_key: Optional master key (for Chromium-based browsers)
        decrypt_enabled: Whether decryption is enabled
        
    Returns:
        Decrypted password string or None if decryption fails/disabled
    """
    if not decrypt_enabled:
        return None
    
    decrypt_func = get_decrypt_function()
    if decrypt_func is None:
        return None
    
    return decrypt_func(password_data, master_key)

