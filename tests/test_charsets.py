"""Tests for character set handling."""

import pytest
from password_generator.charsets import (
    get_charset,
    get_charset_size,
    LOWERCASE,
    UPPERCASE,
    DIGITS,
    SYMBOLS,
    AMBIGUOUS_LOWERCASE,
    AMBIGUOUS_UPPERCASE,
    AMBIGUOUS_DIGITS,
    AMBIGUOUS_SYMBOLS,
)


class TestCharsetGeneration:
    """Test character set generation."""
    
    def test_get_charset_default(self):
        """Test default charset includes all types."""
        charset = get_charset()
        
        assert len(charset) > 0
        assert any(c.islower() for c in charset)
        assert any(c.isupper() for c in charset)
        assert any(c.isdigit() for c in charset)
        assert any(c in SYMBOLS for c in charset)
    
    def test_get_charset_lowercase_only(self):
        """Test charset with only lowercase."""
        charset = get_charset(
            include_uppercase=False,
            include_digits=False,
            include_symbols=False,
        )
        
        assert charset == LOWERCASE
        assert all(c.islower() for c in charset)
    
    def test_get_charset_exclude_ambiguous(self):
        """Test excluding ambiguous characters."""
        charset = get_charset(exclude_ambiguous=True)
        
        # Should not contain ambiguous characters
        ambiguous = AMBIGUOUS_LOWERCASE | AMBIGUOUS_UPPERCASE | AMBIGUOUS_DIGITS | AMBIGUOUS_SYMBOLS
        assert not any(c in ambiguous for c in charset)
    
    def test_get_charset_empty(self):
        """Test that all disabled charsets raise error."""
        with pytest.raises(ValueError):
            get_charset(
                include_lowercase=False,
                include_uppercase=False,
                include_digits=False,
                include_symbols=False,
            )
    
    def test_get_charset_size(self):
        """Test charset size calculation."""
        # Default charset
        size = get_charset_size()
        assert size == len(LOWERCASE) + len(UPPERCASE) + len(DIGITS) + len(SYMBOLS)
        
        # Only lowercase
        size = get_charset_size(
            include_uppercase=False,
            include_digits=False,
            include_symbols=False,
        )
        assert size == len(LOWERCASE)
        
        # With ambiguous exclusion
        size_with_amb = get_charset_size(exclude_ambiguous=True)
        size_without_amb = get_charset_size(exclude_ambiguous=False)
        assert size_with_amb < size_without_amb

