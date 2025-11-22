"""Tests for passphrase generation."""

import pytest
from password_generator.passphrase import (
    generate_passphrase,
    calculate_passphrase_entropy,
    WORDS,
)


class TestPassphraseGeneration:
    """Test passphrase generation."""
    
    def test_generate_passphrase_basic(self):
        """Test basic passphrase generation."""
        phrase = generate_passphrase(num_words=4)
        
        words = phrase.split("-")
        assert len(words) == 4
        assert all(word in WORDS for word in words)
    
    def test_generate_passphrase_custom_separator(self):
        """Test passphrase with custom separator."""
        phrase = generate_passphrase(num_words=3, separator=" ")
        words = phrase.split(" ")
        assert len(words) == 3
    
    def test_generate_passphrase_capitalize(self):
        """Test passphrase with capitalization."""
        phrase = generate_passphrase(num_words=4, capitalize=True)
        words = phrase.split("-")
        assert all(word[0].isupper() for word in words)
    
    def test_generate_passphrase_different_words(self):
        """Test that multiple passphrases are different."""
        phrases = [generate_passphrase(num_words=4) for _ in range(5)]
        assert len(set(phrases)) == 5  # All should be unique
    
    def test_generate_passphrase_invalid_num_words(self):
        """Test that invalid number of words raises error."""
        with pytest.raises(ValueError):
            generate_passphrase(num_words=0)
        
        with pytest.raises(ValueError):
            generate_passphrase(num_words=25)


class TestPassphraseEntropy:
    """Test passphrase entropy calculation."""
    
    def test_calculate_passphrase_entropy(self):
        """Test passphrase entropy calculation."""
        entropy = calculate_passphrase_entropy(4, len(WORDS))
        expected = 4 * (len(WORDS).bit_length() - 1)  # Approximate
        assert entropy > 0
        assert entropy > 40  # 4 words from ~2000 word list should have good entropy
    
    def test_passphrase_entropy_scales(self):
        """Test that entropy scales with number of words."""
        entropy_4 = calculate_passphrase_entropy(4, len(WORDS))
        entropy_8 = calculate_passphrase_entropy(8, len(WORDS))
        assert entropy_8 > entropy_4

