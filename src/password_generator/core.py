"""
Core password generation logic using cryptographically secure randomness.

Security note: This module uses Python's secrets module, which provides
cryptographically strong random numbers suitable for generating security-sensitive
data such as passwords. Never use random module for password generation.
"""

import secrets
import math
from typing import List, Optional, Set
from enum import Enum

from .charsets import get_charset, get_charset_size


class StrengthLevel(Enum):
    """Password strength classification based on entropy."""
    WEAK = "Weak"
    ACCEPTABLE = "Acceptable"
    STRONG = "Strong"
    ROBUST = "Robust"


def calculate_entropy(length: int, charset_size: int) -> float:
    """
    Calculate password entropy in bits.
    
    Entropy = log2(charset_size^length) = length * log2(charset_size)
    
    This follows NIST SP 800-63B guidance on password entropy estimation.
    
    Args:
        length: Password length
        charset_size: Size of the character set
    
    Returns:
        Entropy in bits (float)
    """
    if charset_size <= 0 or length <= 0:
        return 0.0
    return length * math.log2(charset_size)


def classify_strength(entropy: float) -> StrengthLevel:
    """
    Classify password strength based on entropy.
    
    Thresholds (aligned with NIST SP 800-63B and OWASP guidance):
    - Weak: < 50 bits (insufficient for most use cases)
    - Acceptable: 50-80 bits (suitable for general use)
    - Strong: 80-128 bits (suitable for admin/privileged accounts)
    - Robust: > 128 bits (suitable for high-security scenarios)
    
    Args:
        entropy: Entropy in bits
    
    Returns:
        StrengthLevel enum value
    """
    if entropy < 50:
        return StrengthLevel.WEAK
    elif entropy < 80:
        return StrengthLevel.ACCEPTABLE
    elif entropy < 128:
        return StrengthLevel.STRONG
    else:
        return StrengthLevel.ROBUST


def generate_password(
    length: int,
    charset: Set[str],
    ensure_all_types: bool = False,
    required_lowercase: Optional[Set[str]] = None,
    required_uppercase: Optional[Set[str]] = None,
    required_digits: Optional[Set[str]] = None,
    required_symbols: Optional[Set[str]] = None,
) -> str:
    """
    Generate a single password using cryptographically secure randomness.
    
    Security note: Uses secrets.choice() which is cryptographically secure
    and suitable for generating passwords. This is the recommended approach
    per Python security best practices.
    
    Args:
        length: Desired password length
        charset: Set of characters to choose from
        ensure_all_types: If True, ensure at least one character from each enabled type
        required_lowercase: Optional set of lowercase chars that must appear
        required_uppercase: Optional set of uppercase chars that must appear
        required_digits: Optional set of digits that must appear
        required_symbols: Optional set of symbols that must appear
    
    Returns:
        Generated password string
    
    Raises:
        ValueError: If length is invalid or charset is empty
    """
    if length < 1:
        raise ValueError("Password length must be at least 1")
    
    if not charset:
        raise ValueError("Character set cannot be empty")
    
    charset_list = list(charset)
    
    # Generate password using cryptographically secure random selection
    password_chars = [secrets.choice(charset_list) for _ in range(length)]
    
    # If ensure_all_types is True, guarantee at least one of each required type
    if ensure_all_types:
        required_sets = []
        if required_lowercase:
            required_sets.append(("lowercase", required_lowercase))
        if required_uppercase:
            required_sets.append(("uppercase", required_uppercase))
        if required_digits:
            required_sets.append(("digits", required_digits))
        if required_symbols:
            required_sets.append(("symbols", required_symbols))
        
        # Ensure at least one character from each required type
        for name, required_chars in required_sets:
            # Check if any required char is already in password
            if not any(c in required_chars for c in password_chars):
                # Replace a random position with a required character
                pos = secrets.randbelow(length)
                password_chars[pos] = secrets.choice(list(required_chars))
    
    return "".join(password_chars)


def generate_passwords(
    count: int,
    length: int,
    charset: Set[str],
    ensure_all_types: bool = False,
    required_lowercase: Optional[Set[str]] = None,
    required_uppercase: Optional[Set[str]] = None,
    required_digits: Optional[Set[str]] = None,
    required_symbols: Optional[Set[str]] = None,
) -> List[str]:
    """
    Generate multiple passwords.
    
    Each password is generated independently using cryptographically secure randomness.
    
    Args:
        count: Number of passwords to generate
        length: Desired password length
        charset: Set of characters to choose from
        ensure_all_types: If True, ensure at least one character from each enabled type
        required_lowercase: Optional set of lowercase chars that must appear
        required_uppercase: Optional set of uppercase chars that must appear
        required_digits: Optional set of digits that must appear
        required_symbols: Optional set of symbols that must appear
    
    Returns:
        List of generated passwords
    """
    return [
        generate_password(
            length=length,
            charset=charset,
            ensure_all_types=ensure_all_types,
            required_lowercase=required_lowercase,
            required_uppercase=required_uppercase,
            required_digits=required_digits,
            required_symbols=required_symbols,
        )
        for _ in range(count)
    ]


def analyze_password(password: str, charset_size: int) -> dict:
    """
    Analyze a password and return metadata including entropy and strength.
    
    Args:
        password: The password to analyze
        charset_size: Size of the character set used to generate it
    
    Returns:
        Dictionary with analysis results:
        - length: Password length
        - charset_size: Character set size
        - entropy: Entropy in bits
        - strength: StrengthLevel enum value
    """
    length = len(password)
    entropy = calculate_entropy(length, charset_size)
    strength = classify_strength(entropy)
    
    return {
        "length": length,
        "charset_size": charset_size,
        "entropy": entropy,
        "strength": strength,
    }

