"""Tests for preset configurations."""

import pytest
from password_generator.presets import get_preset, PRESETS, PasswordConfig


class TestPresets:
    """Test preset configurations."""
    
    def test_get_preset_valid(self):
        """Test getting valid presets."""
        for preset_name in PRESETS.keys():
            config = get_preset(preset_name)
            assert isinstance(config, PasswordConfig)
            assert config.length > 0
            assert config.min_entropy > 0
    
    def test_get_preset_invalid(self):
        """Test getting invalid preset raises error."""
        with pytest.raises(ValueError):
            get_preset("nonexistent")
    
    def test_preset_admin(self):
        """Test admin preset has high security settings."""
        config = get_preset("admin")
        assert config.length >= 20
        assert config.min_entropy >= 80
        assert all([
            config.include_lowercase,
            config.include_uppercase,
            config.include_digits,
            config.include_symbols,
        ])
    
    def test_preset_human(self):
        """Test human preset excludes ambiguous characters."""
        config = get_preset("human")
        assert config.exclude_ambiguous is True
    
    def test_preset_default(self):
        """Test default preset has reasonable settings."""
        config = get_preset("default")
        assert config.length >= 16
        assert config.min_entropy >= 50

