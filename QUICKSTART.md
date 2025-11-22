# Quick Start Guide

## Installation

```bash
# Create and activate virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: Install clipboard support
pip install pyperclip
```

**Important**: Always activate the virtual environment before running commands!

## Quick Examples

**Make sure your virtual environment is activated first!**

### Generate a Default Password

```bash
# Using Python directly (with venv activated)
python cli/main.py generate

# Or using the helper script
./run.sh generate
```

### Generate an Admin Password (24 chars, high entropy)

```bash
python cli/main.py generate --preset admin
```

### Generate a Human-Readable Password (no ambiguous chars)

```bash
python cli/main.py generate --preset human
```

### Generate a Passphrase

```bash
python cli/main.py passphrase --words 6
```

### Generate Multiple Passwords

```bash
python cli/main.py generate --count 5 --length 20
```

### Copy to Clipboard

```bash
python cli/main.py generate --copy
```

## Start Web Interface

```bash
python web/app.py
```

Then open: http://127.0.0.1:8000

## Run Tests

```bash
PYTHONPATH=src pytest tests/ -v
```

## Project Structure

```
password-generator/
├── src/password_generator/  # Core library
├── cli/                     # CLI interface
├── web/                     # Web interface
├── tests/                   # Test suite
└── requirements.txt         # Dependencies
```

## Security Notes

- ✅ Uses cryptographically secure randomness (`secrets` module)
- ✅ No password logging or storage
- ✅ Secure defaults (16+ chars, full charset)
- ⚠️ Clipboard may be visible to other apps
- ⚠️ Web interface: use HTTPS in production

For detailed security information, see [SECURITY.md](SECURITY.md).

