"""Tests for validation logic."""

import pytest
from password_generator.validation import validate_config, ValidationError


class TestValidation:
    """Test configuration validation."""
    
    def test_validate_config_valid(self):
        """Test validation of valid configuration."""
        is_valid, warning = validate_config(
            length=16,
            include_lowercase=True,
            include_uppercase=True,
            include_digits=True,
            include_symbols=True,
            exclude_ambiguous=False,
        )
        assert is_valid is True
        assert warning is None
    
    def test_validate_config_all_disabled(self):
        """Test that all character types disabled raises error."""
        with pytest.raises(ValidationError):
            validate_config(
                length=16,
                include_lowercase=False,
                include_uppercase=False,
                include_digits=False,
                include_symbols=False,
                exclude_ambiguous=False,
            )
    
    def test_validate_config_too_short(self):
        """Test that too short passwords require force_weak."""
        with pytest.raises(ValidationError):
            validate_config(
                length=4,
                include_lowercase=True,
                include_uppercase=True,
                include_digits=True,
                include_symbols=True,
                exclude_ambiguous=False,
                force_weak=False,
            )
        
        # Should work with force_weak
        is_valid, warning = validate_config(
            length=4,
            include_lowercase=True,
            include_uppercase=True,
            include_digits=True,
            include_symbols=True,
            exclude_ambiguous=False,
            force_weak=True,
        )
        assert is_valid is True
        assert warning is not None
    
    def test_validate_config_low_entropy(self):
        """Test that low entropy configurations require force_weak."""
        # Very short password with limited charset
        with pytest.raises(ValidationError):
            validate_config(
                length=8,
                include_lowercase=True,
                include_uppercase=False,
                include_digits=False,
                include_symbols=False,
                exclude_ambiguous=False,
                min_entropy=50.0,
                force_weak=False,
            )
    
    def test_validate_config_invalid_length(self):
        """Test that invalid lengths raise error."""
        with pytest.raises(ValidationError):
            validate_config(
                length=0,
                include_lowercase=True,
                include_uppercase=True,
                include_digits=True,
                include_symbols=True,
                exclude_ambiguous=False,
            )
        
        with pytest.raises(ValidationError):
            validate_config(
                length=300,
                include_lowercase=True,
                include_uppercase=True,
                include_digits=True,
                include_symbols=True,
                exclude_ambiguous=False,
            )

