"""
Validation and safety checks for password generation.

This module ensures that user configurations don't lead to weak or insecure passwords.
"""

from typing import Tuple, Optional
from .charsets import get_charset_size
from .core import calculate_entropy, classify_strength, StrengthLevel


class ValidationError(Exception):
    """Raised when password configuration is invalid or insecure."""
    pass


def validate_config(
    length: int,
    include_lowercase: bool,
    include_uppercase: bool,
    include_digits: bool,
    include_symbols: bool,
    exclude_ambiguous: bool,
    min_entropy: float = 50.0,
    force_weak: bool = False,
) -> Tuple[bool, Optional[str]]:
    """
    Validate password generation configuration.
    
    Checks:
    1. At least one character type is enabled
    2. Length is reasonable (>= 8, <= 256)
    3. Entropy meets minimum threshold (unless force_weak is True)
    
    Args:
        length: Password length
        include_lowercase: Include lowercase letters
        include_uppercase: Include uppercase letters
        include_digits: Include digits
        include_symbols: Include symbols
        exclude_ambiguous: Exclude ambiguous characters
        min_entropy: Minimum acceptable entropy in bits
        force_weak: If True, allow configurations below minimum entropy
    
    Returns:
        Tuple of (is_valid, warning_message)
        - is_valid: True if configuration is acceptable
        - warning_message: Warning message if configuration is weak (but allowed)
    
    Raises:
        ValidationError: If configuration is invalid and cannot be used
    """
    # Check that at least one character type is enabled
    if not any([include_lowercase, include_uppercase, include_digits, include_symbols]):
        raise ValidationError(
            "At least one character type must be enabled (lowercase, uppercase, digits, or symbols)"
        )
    
    # Check length bounds
    if length < 1:
        raise ValidationError("Password length must be at least 1")
    
    if length > 256:
        raise ValidationError("Password length cannot exceed 256 characters")
    
    # Check minimum length for security (NIST SP 800-63B recommends at least 8)
    if length < 8:
        if not force_weak:
            raise ValidationError(
                f"Password length ({length}) is below recommended minimum (8). "
                "Use --force-weak to override."
            )
        return True, f"WARNING: Password length ({length}) is below recommended minimum (8)"
    
    # Calculate entropy
    charset_size = get_charset_size(
        include_lowercase=include_lowercase,
        include_uppercase=include_uppercase,
        include_digits=include_digits,
        include_symbols=include_symbols,
        exclude_ambiguous=exclude_ambiguous,
    )
    
    entropy = calculate_entropy(length, charset_size)
    strength = classify_strength(entropy)
    
    # Check entropy threshold
    if entropy < min_entropy:
        if not force_weak:
            raise ValidationError(
                f"Password entropy ({entropy:.1f} bits) is below minimum threshold ({min_entropy} bits). "
                f"Strength: {strength.value}. Use --force-weak to override."
            )
        return True, (
            f"WARNING: Password entropy ({entropy:.1f} bits) is below recommended minimum "
            f"({min_entropy} bits). Strength: {strength.value}"
        )
    
    # Check if strength is weak but above minimum
    if strength == StrengthLevel.WEAK and not force_weak:
        return True, (
            f"WARNING: Generated password will be WEAK (entropy: {entropy:.1f} bits). "
            "Consider increasing length or enabling more character types. "
            "Use --force-weak to suppress this warning."
        )
    
    return True, None

