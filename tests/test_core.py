"""Tests for core password generation logic."""

import pytest
from password_generator.core import (
    generate_password,
    generate_passwords,
    calculate_entropy,
    classify_strength,
    analyze_password,
    StrengthLevel,
)
from password_generator.charsets import get_charset, LOWERCASE, UPPERCASE, DIGITS, SYMBOLS


class TestEntropyCalculation:
    """Test entropy calculation functions."""
    
    def test_calculate_entropy_basic(self):
        """Test basic entropy calculation."""
        # 8 characters from 26 lowercase = 8 * log2(26) ≈ 37.6 bits
        entropy = calculate_entropy(8, 26)
        assert entropy > 37 and entropy < 38
        
        # 16 characters from 94 (all ASCII printable) = 16 * log2(94) ≈ 105 bits
        entropy = calculate_entropy(16, 94)
        assert entropy > 104 and entropy < 106
    
    def test_calculate_entropy_zero(self):
        """Test entropy calculation with zero inputs."""
        assert calculate_entropy(0, 10) == 0.0
        assert calculate_entropy(10, 0) == 0.0
    
    def test_classify_strength(self):
        """Test strength classification."""
        assert classify_strength(30) == StrengthLevel.WEAK
        assert classify_strength(60) == StrengthLevel.ACCEPTABLE
        assert classify_strength(100) == StrengthLevel.STRONG
        assert classify_strength(150) == StrengthLevel.ROBUST


class TestPasswordGeneration:
    """Test password generation functions."""
    
    def test_generate_password_basic(self):
        """Test basic password generation."""
        charset = get_charset()
        password = generate_password(16, charset)
        
        assert len(password) == 16
        assert all(c in charset for c in password)
    
    def test_generate_password_length(self):
        """Test password generation with different lengths."""
        charset = get_charset()
        
        for length in [8, 16, 32, 64]:
            password = generate_password(length, charset)
            assert len(password) == length
    
    def test_generate_password_charset_respect(self):
        """Test that generated passwords respect character set."""
        # Only lowercase
        charset = get_charset(include_uppercase=False, include_digits=False, include_symbols=False)
        password = generate_password(20, charset)
        assert all(c.islower() for c in password)
        
        # Only digits
        charset = get_charset(include_lowercase=False, include_uppercase=False, include_symbols=False)
        password = generate_password(10, charset)
        assert all(c.isdigit() for c in password)
    
    def test_generate_password_ensure_all_types(self):
        """Test that ensure_all_types guarantees character presence."""
        charset = get_charset()
        password = generate_password(
            20,
            charset,
            ensure_all_types=True,
            required_lowercase=LOWERCASE,
            required_uppercase=UPPERCASE,
            required_digits=DIGITS,
            required_symbols=SYMBOLS,
        )
        
        assert any(c.islower() for c in password)
        assert any(c.isupper() for c in password)
        assert any(c.isdigit() for c in password)
        assert any(c in SYMBOLS for c in password)
    
    def test_generate_passwords_count(self):
        """Test generating multiple passwords."""
        charset = get_charset()
        passwords = generate_passwords(5, 16, charset)
        
        assert len(passwords) == 5
        assert all(len(p) == 16 for p in passwords)
        # Passwords should be different (very high probability)
        assert len(set(passwords)) == 5
    
    def test_generate_password_invalid_length(self):
        """Test that invalid length raises error."""
        charset = get_charset()
        
        with pytest.raises(ValueError):
            generate_password(0, charset)
        
        with pytest.raises(ValueError):
            generate_password(-1, charset)
    
    def test_generate_password_empty_charset(self):
        """Test that empty charset raises error."""
        with pytest.raises(ValueError):
            generate_password(10, set())


class TestPasswordAnalysis:
    """Test password analysis functions."""
    
    def test_analyze_password(self):
        """Test password analysis."""
        charset_size = 94  # All ASCII printable
        password = "Test123!"
        
        analysis = analyze_password(password, charset_size)
        
        assert analysis["length"] == len(password)
        assert analysis["charset_size"] == charset_size
        assert analysis["entropy"] > 0
        assert isinstance(analysis["strength"], StrengthLevel)
    
    def test_analyze_password_entropy_calculation(self):
        """Test that analysis entropy matches calculation."""
        charset_size = 62  # Letters + digits
        password = "a" * 16
        
        analysis = analyze_password(password, charset_size)
        expected_entropy = calculate_entropy(16, charset_size)
        
        assert abs(analysis["entropy"] - expected_entropy) < 0.01


class TestRandomness:
    """Test randomness properties of generated passwords."""
    
    def test_passwords_are_different(self):
        """Test that multiple passwords are different."""
        charset = get_charset()
        passwords = [generate_password(16, charset) for _ in range(10)]
        
        # All passwords should be unique (very high probability with CSPRNG)
        assert len(set(passwords)) == 10
    
    def test_character_distribution(self):
        """Test that characters are selected from entire charset."""
        charset = get_charset(include_lowercase=True, include_uppercase=False, 
                             include_digits=False, include_symbols=False)
        # Generate long password to increase chance of seeing all characters
        password = generate_password(100, charset)
        
        # Should see multiple different characters
        unique_chars = set(password)
        assert len(unique_chars) > 10  # Should see many different lowercase letters

