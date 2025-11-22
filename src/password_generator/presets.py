"""
Password generation presets for common use cases.

These presets follow security best practices and NIST SP 800-63B guidance.
"""

from dataclasses import dataclass
from typing import Optional

from .charsets import LOWERCASE, UPPERCASE, DIGITS, SYMBOLS


@dataclass
class PasswordConfig:
    """Configuration for password generation."""
    length: int
    include_lowercase: bool
    include_uppercase: bool
    include_digits: bool
    include_symbols: bool
    exclude_ambiguous: bool
    ensure_all_types: bool = True
    min_entropy: float = 50.0  # Minimum acceptable entropy in bits


# Preset configurations following security best practices
PRESETS = {
    "admin": PasswordConfig(
        length=24,
        include_lowercase=True,
        include_uppercase=True,
        include_digits=True,
        include_symbols=True,
        exclude_ambiguous=False,
        ensure_all_types=True,
        min_entropy=100.0,  # High entropy for privileged accounts
    ),
    "human": PasswordConfig(
        length=16,
        include_lowercase=True,
        include_uppercase=True,
        include_digits=True,
        include_symbols=True,
        exclude_ambiguous=True,  # More readable
        ensure_all_types=True,
        min_entropy=70.0,
    ),
    "passphrase": PasswordConfig(
        length=20,  # Will be overridden for word-based passphrases
        include_lowercase=True,
        include_uppercase=False,
        include_digits=False,
        include_symbols=False,
        exclude_ambiguous=True,
        ensure_all_types=False,
        min_entropy=80.0,
    ),
    "default": PasswordConfig(
        length=16,
        include_lowercase=True,
        include_uppercase=True,
        include_digits=True,
        include_symbols=True,
        exclude_ambiguous=False,
        ensure_all_types=True,
        min_entropy=70.0,
    ),
}


def get_preset(name: str) -> PasswordConfig:
    """
    Get a preset configuration by name.
    
    Args:
        name: Preset name (admin, human, passphrase, default)
    
    Returns:
        PasswordConfig instance
    
    Raises:
        ValueError: If preset name is unknown
    """
    if name not in PRESETS:
        raise ValueError(
            f"Unknown preset: {name}. Available presets: {', '.join(PRESETS.keys())}"
        )
    return PRESETS[name]

