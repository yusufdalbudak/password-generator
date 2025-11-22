#!/usr/bin/env python3
"""
CLI interface for the secure password generator.

Security note: Generated passwords are never logged, stored, or transmitted.
They are only displayed to stdout and optionally copied to clipboard.
"""

import sys
import click
from typing import Optional

# Add src to path for imports
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from password_generator.core import (
    generate_passwords,
    analyze_password,
    StrengthLevel,
)
from password_generator.charsets import get_charset, LOWERCASE, UPPERCASE, DIGITS, SYMBOLS
from password_generator.presets import get_preset, PRESETS
from password_generator.validation import validate_config, ValidationError
from password_generator.passphrase import generate_passphrase, calculate_passphrase_entropy, WORDS


def copy_to_clipboard(text: str) -> bool:
    """
    Attempt to copy text to clipboard.
    
    Returns True if successful, False otherwise.
    """
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except ImportError:
        return False
    except Exception:
        return False


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """
    Professional-grade secure password generator.
    
    Uses cryptographically secure randomness (secrets module) to generate
    strong passwords suitable for corporate and security-sensitive environments.
    """
    pass


@cli.command()
@click.option(
    "--length", "-l",
    type=int,
    default=None,
    help="Password length (default: 16, minimum: 8 recommended)"
)
@click.option(
    "--count", "-n",
    type=int,
    default=1,
    help="Number of passwords to generate (default: 1)"
)
@click.option(
    "--no-lowercase",
    is_flag=True,
    help="Exclude lowercase letters"
)
@click.option(
    "--no-uppercase",
    is_flag=True,
    help="Exclude uppercase letters"
)
@click.option(
    "--no-digits",
    is_flag=True,
    help="Exclude digits"
)
@click.option(
    "--no-symbols",
    is_flag=True,
    help="Exclude symbols"
)
@click.option(
    "--exclude-ambiguous",
    is_flag=True,
    help="Exclude ambiguous characters (0, O, 1, l, I, |, ;, :, ,, ., <, >)"
)
@click.option(
    "--preset",
    type=click.Choice(list(PRESETS.keys()), case_sensitive=False),
    help=f"Use a preset configuration: {', '.join(PRESETS.keys())}"
)
@click.option(
    "--force-weak",
    is_flag=True,
    help="Allow weak password configurations (not recommended)"
)
@click.option(
    "--copy",
    is_flag=True,
    help="Copy first generated password to clipboard (requires pyperclip)"
)
@click.option(
    "--quiet", "-q",
    is_flag=True,
    help="Only output passwords, no analysis or warnings"
)
def generate(
    length: Optional[int],
    count: int,
    no_lowercase: bool,
    no_uppercase: bool,
    no_digits: bool,
    no_symbols: bool,
    exclude_ambiguous: bool,
    preset: Optional[str],
    force_weak: bool,
    copy: bool,
    quiet: bool,
):
    """Generate secure passwords."""
    # Apply preset if specified
    if preset:
        config = get_preset(preset.lower())
        include_lowercase = config.include_lowercase and not no_lowercase
        include_uppercase = config.include_uppercase and not no_uppercase
        include_digits = config.include_digits and not no_digits
        include_symbols = config.include_symbols and not no_symbols
        exclude_ambiguous = exclude_ambiguous or config.exclude_ambiguous
        length = length or config.length
        min_entropy = config.min_entropy
    else:
        include_lowercase = not no_lowercase
        include_uppercase = not no_uppercase
        include_digits = not no_digits
        include_symbols = not no_symbols
        length = length or 16
        min_entropy = 50.0
    
    # Validate configuration
    try:
        is_valid, warning = validate_config(
            length=length,
            include_lowercase=include_lowercase,
            include_uppercase=include_uppercase,
            include_digits=include_digits,
            include_symbols=include_symbols,
            exclude_ambiguous=exclude_ambiguous,
            min_entropy=min_entropy,
            force_weak=force_weak,
        )
        
        if warning and not quiet:
            click.echo(click.style(warning, fg="yellow"), err=True)
    except ValidationError as e:
        click.echo(click.style(f"Error: {e}", fg="red"), err=True)
        sys.exit(1)
    
    # Build character set
    try:
        charset = get_charset(
            include_lowercase=include_lowercase,
            include_uppercase=include_uppercase,
            include_digits=include_digits,
            include_symbols=include_symbols,
            exclude_ambiguous=exclude_ambiguous,
        )
    except ValueError as e:
        click.echo(click.style(f"Error: {e}", fg="red"), err=True)
        sys.exit(1)
    
    # Determine required character sets for ensure_all_types
    required_lowercase = LOWERCASE if include_lowercase else None
    required_uppercase = UPPERCASE if include_uppercase else None
    required_digits = DIGITS if include_digits else None
    required_symbols = SYMBOLS if include_symbols else None
    
    # Generate passwords
    try:
        passwords = generate_passwords(
            count=count,
            length=length,
            charset=charset,
            ensure_all_types=True,
            required_lowercase=required_lowercase,
            required_uppercase=required_uppercase,
            required_digits=required_digits,
            required_symbols=required_symbols,
        )
    except Exception as e:
        click.echo(click.style(f"Error generating passwords: {e}", fg="red"), err=True)
        sys.exit(1)
    
    # Display passwords and analysis
    for i, password in enumerate(passwords, 1):
        if not quiet:
            if count > 1:
                click.echo(f"\nPassword {i}:", err=True)
            
            # Analyze password
            charset_size = len(charset)
            analysis = analyze_password(password, charset_size)
            
            # Display analysis
            click.echo(f"  Length: {analysis['length']}", err=True)
            click.echo(f"  Character set size: {analysis['charset_size']}", err=True)
            click.echo(f"  Entropy: {analysis['entropy']:.2f} bits", err=True)
            
            # Color-code strength
            strength = analysis['strength']
            if strength == StrengthLevel.WEAK:
                strength_color = "red"
            elif strength == StrengthLevel.ACCEPTABLE:
                strength_color = "yellow"
            elif strength == StrengthLevel.STRONG:
                strength_color = "green"
            else:  # ROBUST
                strength_color = "bright_green"
            
            click.echo(
                f"  Strength: {click.style(strength.value, fg=strength_color)}",
                err=True
            )
        
        # Output password to stdout (so it can be piped)
        click.echo(password)
    
    # Copy to clipboard if requested
    if copy and passwords:
        if copy_to_clipboard(passwords[0]):
            if not quiet:
                click.echo(
                    click.style(
                        "\n✓ Password copied to clipboard (may be visible to other apps)",
                        fg="green"
                    ),
                    err=True
                )
        else:
            if not quiet:
                click.echo(
                    click.style(
                        "\n⚠ Could not copy to clipboard (install pyperclip: pip install pyperclip)",
                        fg="yellow"
                    ),
                    err=True
                )


@cli.command()
@click.option(
    "--words", "-w",
    type=int,
    default=4,
    help="Number of words in passphrase (default: 4)"
)
@click.option(
    "--separator", "-s",
    default="-",
    help="Separator between words (default: -)"
)
@click.option(
    "--capitalize", "-c",
    is_flag=True,
    help="Capitalize first letter of each word"
)
@click.option(
    "--count", "-n",
    type=int,
    default=1,
    help="Number of passphrases to generate (default: 1)"
)
@click.option(
    "--copy",
    is_flag=True,
    help="Copy first generated passphrase to clipboard"
)
@click.option(
    "--quiet", "-q",
    is_flag=True,
    help="Only output passphrases, no analysis"
)
def passphrase(
    words: int,
    separator: str,
    capitalize: bool,
    count: int,
    copy: bool,
    quiet: bool,
):
    """Generate secure passphrases from word lists."""
    if words < 1 or words > 20:
        click.echo(click.style("Error: Number of words must be between 1 and 20", fg="red"), err=True)
        sys.exit(1)
    
    # Generate passphrases
    try:
        passphrases = [
            generate_passphrase(
                num_words=words,
                separator=separator,
                capitalize=capitalize,
            )
            for _ in range(count)
        ]
    except Exception as e:
        click.echo(click.style(f"Error generating passphrases: {e}", fg="red"), err=True)
        sys.exit(1)
    
    # Display passphrases and analysis
    for i, phrase in enumerate(passphrases, 1):
        if not quiet:
            if count > 1:
                click.echo(f"\nPassphrase {i}:", err=True)
            
            # Calculate entropy
            entropy = calculate_passphrase_entropy(words, len(WORDS))
            click.echo(f"  Words: {words}", err=True)
            click.echo(f"  Word list size: {len(WORDS)}", err=True)
            click.echo(f"  Entropy: {entropy:.2f} bits", err=True)
            
            # Classify strength
            if entropy < 50:
                strength = "Weak"
                strength_color = "red"
            elif entropy < 80:
                strength = "Acceptable"
                strength_color = "yellow"
            elif entropy < 128:
                strength = "Strong"
                strength_color = "green"
            else:
                strength = "Robust"
                strength_color = "bright_green"
            
            click.echo(
                f"  Strength: {click.style(strength, fg=strength_color)}",
                err=True
            )
        
        # Output passphrase to stdout
        click.echo(phrase)
    
    # Copy to clipboard if requested
    if copy and passphrases:
        if copy_to_clipboard(passphrases[0]):
            if not quiet:
                click.echo(
                    click.style(
                        "\n✓ Passphrase copied to clipboard (may be visible to other apps)",
                        fg="green"
                    ),
                    err=True
                )
        else:
            if not quiet:
                click.echo(
                    click.style(
                        "\n⚠ Could not copy to clipboard (install pyperclip: pip install pyperclip)",
                        fg="yellow"
                    ),
                    err=True
                )


if __name__ == "__main__":
    cli()

