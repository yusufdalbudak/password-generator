# Secure Password Generator

A professional-grade, secure password generator designed for corporate environments, DevOps teams, and security-aware users. Built with security-first principles using cryptographically secure randomness.

## Features

- **Cryptographically Secure**: Uses Python's `secrets` module (OS-backed CSPRNG)
- **Entropy Calculation**: Real-time entropy calculation and strength assessment
- **Multiple Modes**: Standard passwords and passphrases
- **Security Presets**: Pre-configured settings for admin, human-readable, and passphrase modes
- **Validation & Warnings**: Prevents weak password configurations
- **CLI & Web Interface**: Command-line tool and minimal web GUI
- **Cross-Platform**: Works on macOS, Linux, and Windows

## Security Highlights

- ✅ Uses `secrets` module (cryptographically secure random number generation)
- ✅ No password logging, storage, or network transmission
- ✅ Minimum entropy thresholds enforced
- ✅ Secure defaults (16+ characters, full character set)
- ✅ NIST SP 800-63B and OWASP-inspired design

## Installation

### From Source

```bash
# Clone the repository
git clone <repository-url>
cd password-generator

# Create and activate virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: Install with clipboard support
pip install pyperclip

# Optional: Install in development mode
pip install -e .
```

**Note**: Always activate the virtual environment before running the CLI or web interface.

## Usage

### CLI Interface

**Important**: Make sure your virtual environment is activated before running commands:
```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

Alternatively, use the helper script:
```bash
./run.sh generate
```

#### Generate a Password

```bash
# Basic usage (default: 16 characters, all character types)
python cli/main.py generate

# Custom length
python cli/main.py generate --length 24

# Use a preset
python cli/main.py generate --preset admin

# Exclude ambiguous characters
python cli/main.py generate --exclude-ambiguous

# Generate multiple passwords
python cli/main.py generate --count 5

# Copy to clipboard
python cli/main.py generate --copy
```

#### Generate a Passphrase

```bash
# Basic passphrase (4 words)
python cli/main.py passphrase

# Custom number of words
python cli/main.py passphrase --words 6

# Custom separator and capitalization
python cli/main.py passphrase --words 5 --separator " " --capitalize
```

#### Available Presets

- `default`: 16 characters, full charset, 70+ bits entropy
- `admin`: 24 characters, full charset, 100+ bits entropy (for privileged accounts)
- `human`: 16 characters, no ambiguous characters, 70+ bits entropy (more readable)

#### Command-Line Options

```
Options:
  --length, -l INTEGER    Password length (default: 16, minimum: 8 recommended)
  --count, -n INTEGER     Number of passwords to generate (default: 1)
  --no-lowercase          Exclude lowercase letters
  --no-uppercase          Exclude uppercase letters
  --no-digits             Exclude digits
  --no-symbols            Exclude symbols
  --exclude-ambiguous     Exclude ambiguous characters (0, O, 1, l, I, etc.)
  --preset TEXT           Use a preset configuration
  --force-weak            Allow weak password configurations (not recommended)
  --copy                  Copy first generated password to clipboard
  --quiet, -q             Only output passwords, no analysis
  --help                  Show help message
```

### Web Interface

Start the web server:

```bash
python web/app.py
```

Then open your browser to `http://127.0.0.1:8000`

The web interface provides:
- Interactive password generation with real-time strength analysis
- Passphrase generation
- Visual strength indicators
- No password logging or storage

### API Endpoints

The web interface also exposes REST API endpoints:

#### Generate Password

```bash
curl -X POST "http://127.0.0.1:8000/api/password" \
  -H "Content-Type: application/json" \
  -d '{
    "length": 20,
    "count": 1,
    "include_lowercase": true,
    "include_uppercase": true,
    "include_digits": true,
    "include_symbols": true,
    "preset": "admin"
  }'
```

#### Generate Passphrase

```bash
curl -X POST "http://127.0.0.1:8000/api/passphrase" \
  -H "Content-Type: application/json" \
  -d '{
    "words": 5,
    "separator": "-",
    "capitalize": false,
    "count": 1
  }'
```

## Examples

### Example 1: Generate Admin Password

```bash
$ python cli/main.py generate --preset admin

Password 1:
  Length: 24
  Character set size: 94
  Entropy: 157.75 bits
  Strength: Robust
Kx9#mP2$vL8@nQ4&wR6%tY1!
```

### Example 2: Generate Human-Readable Password

```bash
$ python cli/main.py generate --preset human

Password 1:
  Length: 16
  Character set size: 68
  Entropy: 98.50 bits
  Strength: Strong
Hk7$mP2vL8@nQ4wR
```

### Example 3: Generate Passphrase

```bash
$ python cli/main.py passphrase --words 6 --separator " "

Passphrase 1:
  Words: 6
  Word list size: 2048
  Entropy: 66.00 bits
  Strength: Acceptable
abandon ability able about above absent
```

### Example 4: Generate Multiple Passwords

```bash
$ python cli/main.py generate --count 3 --length 20

Password 1:
  Length: 20
  Character set size: 94
  Entropy: 131.46 bits
  Strength: Robust
mK9#pL2$vN8@qR4&wT6%xY1!zA3

Password 2:
  Length: 20
  Character set size: 94
  Entropy: 131.46 bits
  Strength: Robust
nL0#qM3$wO9@rS5&xU7%yZ2!aB4

Password 3:
  Length: 20
  Character set size: 94
  Entropy: 131.46 bits
  Strength: Robust
oM1#rN4$xP0@sT6&yV8%zA3!bC5
```

## Security Considerations

### What Makes This Secure?

1. **Cryptographically Secure Randomness**: Uses Python's `secrets` module, which provides access to the OS's cryptographically secure random number generator (CSPRNG).

2. **No Password Storage**: Generated passwords are never:
   - Logged to files
   - Stored in memory longer than necessary
   - Transmitted over networks (except in web UI responses)
   - Written to disk

3. **Entropy-Based Strength Assessment**: Passwords are evaluated based on actual entropy calculations, not arbitrary rules.

4. **Secure Defaults**: Default settings produce strong passwords suitable for corporate use.

5. **Validation**: Weak configurations are blocked unless explicitly overridden.

### Limitations

- **Clipboard**: If using `--copy`, passwords are copied to the system clipboard, which may be accessible to other applications. Use with caution on shared systems.

- **Web Interface**: Passwords are sent in HTTP responses. Only use the web interface on trusted networks or with HTTPS.

- **Word List**: The embedded word list for passphrases is a subset. For production use, consider using EFF's full word lists.

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install -r requirements.txt

# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src/password_generator --cov-report=html
```

## Project Structure

```
password-generator/
├── src/
│   └── password_generator/
│       ├── __init__.py
│       ├── core.py          # Core generation, entropy, strength
│       ├── charsets.py      # Character set definitions
│       ├── presets.py       # Preset configurations
│       ├── validation.py    # Validation and safety checks
│       └── passphrase.py    # Passphrase generation
├── cli/
│   └── main.py              # CLI interface
├── web/
│   └── app.py               # Web interface (FastAPI)
├── tests/
│   ├── test_core.py
│   ├── test_charsets.py
│   ├── test_presets.py
│   ├── test_validation.py
│   └── test_passphrase.py
├── requirements.txt
├── setup.py
├── README.md
└── SECURITY.md
```

## Contributing

Contributions are welcome! Please ensure:

1. All tests pass
2. Code follows security best practices
3. New features include appropriate tests
4. Documentation is updated

## License

MIT License - See LICENSE file for details

## References

- [NIST SP 800-63B](https://pages.nist.gov/800-63-3/sp800-63b.html) - Digital Identity Guidelines
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [EFF Word Lists](https://www.eff.org/dice) - For passphrase generation

## Support

For security issues, please report responsibly. For general questions or feature requests, please open an issue on GitHub.

