"""
Character set definitions for password generation.

Security note: These character sets are used with cryptographically secure
random number generation (secrets module) to ensure unpredictable passwords.
"""

import string
from typing import Set, Optional


# Standard character sets
LOWERCASE = set(string.ascii_lowercase)
UPPERCASE = set(string.ascii_uppercase)
DIGITS = set(string.digits)
SYMBOLS = set("!@#$%^&*()_+-=[]{}|;:,.<>?")

# Ambiguous characters that can be confused (e.g., 0/O, 1/l/I)
# Following NIST SP 800-63B guidance on avoiding ambiguous characters
AMBIGUOUS_LOWERCASE = set("l")
AMBIGUOUS_UPPERCASE = set("O")
AMBIGUOUS_DIGITS = set("01")
AMBIGUOUS_SYMBOLS = set("|;:,.<>")

ALL_AMBIGUOUS = AMBIGUOUS_LOWERCASE | AMBIGUOUS_UPPERCASE | AMBIGUOUS_DIGITS | AMBIGUOUS_SYMBOLS


def get_charset(
    include_lowercase: bool = True,
    include_uppercase: bool = True,
    include_digits: bool = True,
    include_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> Set[str]:
    """
    Build a character set based on inclusion flags and ambiguous character exclusion.
    
    Args:
        include_lowercase: Include lowercase letters (a-z)
        include_uppercase: Include uppercase letters (A-Z)
        include_digits: Include digits (0-9)
        include_symbols: Include symbols (!@#$%^&*()_+-=[]{}|;:,.<>?)
        exclude_ambiguous: Exclude ambiguous characters (0, O, 1, l, I, |, ;, :, ,, ., <, >)
    
    Returns:
        Set of characters to use for password generation
    
    Raises:
        ValueError: If all character sets are excluded (empty charset)
    """
    charset = set()
    
    if include_lowercase:
        chars = LOWERCASE
        if exclude_ambiguous:
            chars = chars - AMBIGUOUS_LOWERCASE
        charset.update(chars)
    
    if include_uppercase:
        chars = UPPERCASE
        if exclude_ambiguous:
            chars = chars - AMBIGUOUS_UPPERCASE
        charset.update(chars)
    
    if include_digits:
        chars = DIGITS
        if exclude_ambiguous:
            chars = chars - AMBIGUOUS_DIGITS
        charset.update(chars)
    
    if include_symbols:
        chars = SYMBOLS
        if exclude_ambiguous:
            chars = chars - AMBIGUOUS_SYMBOLS
        charset.update(chars)
    
    if not charset:
        raise ValueError(
            "Cannot create empty character set. At least one character type must be enabled."
        )
    
    return charset


def get_charset_size(
    include_lowercase: bool = True,
    include_uppercase: bool = True,
    include_digits: bool = True,
    include_symbols: bool = True,
    exclude_ambiguous: bool = False,
) -> int:
    """
    Calculate the size of the character set without building it.
    
    Useful for entropy calculations before generation.
    """
    size = 0
    
    if include_lowercase:
        size += len(LOWERCASE)
        if exclude_ambiguous:
            size -= len(AMBIGUOUS_LOWERCASE)
    
    if include_uppercase:
        size += len(UPPERCASE)
        if exclude_ambiguous:
            size -= len(AMBIGUOUS_UPPERCASE)
    
    if include_digits:
        size += len(DIGITS)
        if exclude_ambiguous:
            size -= len(AMBIGUOUS_DIGITS)
    
    if include_symbols:
        size += len(SYMBOLS)
        if exclude_ambiguous:
            size -= len(AMBIGUOUS_SYMBOLS)
    
    return size

