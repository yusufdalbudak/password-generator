# Security Documentation

This document outlines the security design decisions, cryptographic primitives, and security considerations for the Secure Password Generator.

## Security-First Design Principles

This password generator is designed with security as the primary concern, following industry best practices and standards from NIST, OWASP, and security research.

## Cryptographic Primitives

### Random Number Generation

**Implementation**: Python's `secrets` module

**Security Properties**:
- Uses the operating system's cryptographically secure pseudorandom number generator (CSPRNG)
- On Unix-like systems: `/dev/urandom` or `getrandom()` syscall
- On Windows: `CryptGenRandom()` API
- Provides cryptographically strong random numbers suitable for security-sensitive applications

**Why Not `random` Module?**
- Python's `random` module uses a Mersenne Twister PRNG, which is **not cryptographically secure**
- It is predictable and should never be used for password generation
- The `secrets` module is specifically designed for security-sensitive use cases

**Code Reference**: `src/password_generator/core.py` uses `secrets.choice()` for character selection

### Entropy Calculation

**Formula**: `entropy = length × log₂(charset_size)`

**Rationale**:
- Follows information-theoretic entropy calculation
- Aligned with NIST SP 800-63B guidance on password entropy estimation
- Provides accurate measure of password strength

**Strength Thresholds**:
- **Weak**: < 50 bits (insufficient for most use cases)
- **Acceptable**: 50-80 bits (suitable for general use)
- **Strong**: 80-128 bits (suitable for admin/privileged accounts)
- **Robust**: > 128 bits (suitable for high-security scenarios)

**Code Reference**: `src/password_generator/core.py` - `calculate_entropy()` and `classify_strength()`

## Security Features

### 1. No Password Storage or Logging

**Implementation**:
- Passwords are generated in memory and immediately returned
- No file I/O for password storage
- No logging of generated passwords (even at DEBUG level)
- No persistence to disk

**Code References**:
- CLI: `cli/main.py` - Passwords only printed to stdout
- Web: `web/app.py` - Passwords only in HTTP responses, no server-side storage

### 2. Secure Defaults

**Default Configuration**:
- Length: 16 characters (exceeds NIST minimum of 8)
- Character set: Full ASCII printable (uppercase, lowercase, digits, symbols)
- Minimum entropy: 70 bits (exceeds "Acceptable" threshold)
- All character types enabled by default

**Rationale**:
- Defaults should be secure enough for corporate/admin use
- Users must explicitly opt-in to weaker configurations
- Prevents accidental generation of weak passwords

**Code Reference**: `src/password_generator/presets.py` - `PRESETS["default"]`

### 3. Configuration Validation

**Validation Checks**:
1. At least one character type must be enabled
2. Length must be between 1 and 256 characters
3. Minimum length of 8 characters (unless `--force-weak` is used)
4. Entropy must meet minimum threshold (unless `--force-weak` is used)

**Weak Configuration Warnings**:
- Configurations below recommended thresholds trigger warnings
- Users must explicitly use `--force-weak` to proceed with weak configurations
- Warnings clearly explain the security implications

**Code Reference**: `src/password_generator/validation.py`

### 4. Character Set Security

**Ambiguous Character Exclusion**:
- Optional exclusion of characters that can be confused: `0/O`, `1/l/I`, `|`, `;`, `:`, `,`, `.`, `<`, `>`
- Helps prevent user errors when manually entering passwords
- Based on NIST SP 800-63B guidance

**Character Set Size**:
- Full ASCII printable: 94 characters
- Without ambiguous: ~68-88 characters (depending on configuration)
- Larger character sets = higher entropy for same length

**Code Reference**: `src/password_generator/charsets.py`

### 5. Passphrase Generation

**Word List**:
- Embedded word list of ~2000 common words
- Based on EFF's word list recommendations
- Each word selected using cryptographically secure randomness

**Entropy Calculation**:
- `entropy = num_words × log₂(word_list_size)`
- 4 words from 2000-word list ≈ 44 bits
- 6 words from 2000-word list ≈ 66 bits

**Code Reference**: `src/password_generator/passphrase.py`

## Compliance & Standards Alignment

### NIST SP 800-63B

**Alignment Points**:
- ✅ Encourages long, high-entropy passwords
- ✅ Supports passphrase generation
- ✅ Optional ambiguous character exclusion
- ✅ Entropy-based strength assessment
- ✅ No password composition rules (length and entropy are sufficient)

**References**:
- Section 5.1.1.2: Memorized Secret Verifiers
- Section A.3: Strength of Memorized Secrets

### OWASP Application Security Verification Standard (ASVS)

**Alignment Points**:
- ✅ Uses cryptographically secure random number generation
- ✅ No password storage or logging
- ✅ Secure defaults
- ✅ Entropy-based strength assessment

**References**:
- V2.1: Verify that passwords are at least 12 characters in length
- V2.2: Verify that passwords are generated using a cryptographically secure random number generator

## Threat Model & Limitations

### Threat: Weak Randomness

**Mitigation**:
- Uses OS-backed CSPRNG (`secrets` module)
- No custom RNG implementation
- No predictable seeds

**Remaining Risk**: None (if OS CSPRNG is functioning correctly)

### Threat: Password Leakage

**Mitigation**:
- No password storage
- No password logging
- Passwords only in memory during generation

**Remaining Risks**:
- **Clipboard**: If using `--copy`, passwords are in system clipboard (may be accessible to other apps)
- **Web Interface**: Passwords sent in HTTP responses (use HTTPS in production)
- **Memory**: Passwords exist in memory briefly (standard OS memory protection applies)

### Threat: Weak Configuration

**Mitigation**:
- Secure defaults
- Validation with warnings
- Requires explicit override for weak configurations

**Remaining Risk**: User can still generate weak passwords with `--force-weak` flag

### Threat: Predictable Passwords

**Mitigation**:
- Cryptographically secure randomness
- No patterns or sequences
- Each password generated independently

**Remaining Risk**: None (assuming CSPRNG is secure)

## Security Best Practices for Users

1. **Use Appropriate Length**: 
   - General use: 16+ characters
   - Admin/privileged accounts: 24+ characters
   - High-security: 32+ characters

2. **Use Full Character Set**: 
   - Enable all character types (lowercase, uppercase, digits, symbols)
   - Only exclude ambiguous characters if readability is a concern

3. **Avoid Weak Configurations**:
   - Don't use `--force-weak` unless absolutely necessary
   - Heed warnings about weak passwords

4. **Clipboard Security**:
   - Be aware that clipboard contents may be accessible to other applications
   - Clear clipboard after use on shared systems
   - Consider not using `--copy` on untrusted systems

5. **Web Interface Security**:
   - Only use web interface on trusted networks
   - Use HTTPS in production deployments
   - Don't use on public networks without encryption

6. **Password Storage**:
   - Use a password manager to store generated passwords
   - Never store passwords in plain text files
   - Use encryption for password storage

## Security Audit Checklist

When auditing or reviewing this codebase, verify:

- [ ] All random number generation uses `secrets` module (not `random`)
- [ ] No password logging (check for `print()`, `logging`, file I/O with passwords)
- [ ] No password storage (check for database writes, file writes)
- [ ] Secure defaults (check preset configurations)
- [ ] Validation prevents weak passwords (check `validation.py`)
- [ ] Entropy calculations are correct (verify formula)
- [ ] Character set handling is correct (verify charset generation)
- [ ] No network transmission of passwords (except web UI responses, which is expected)

## Reporting Security Issues

If you discover a security vulnerability, please report it responsibly:

1. **Do not** open a public GitHub issue
2. Email security concerns to: [security contact email]
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

We will respond within 48 hours and work to address the issue promptly.

## Security Updates

This document will be updated as security practices evolve and new threats are identified. Check this document periodically for updates.

## References

- [NIST SP 800-63B](https://pages.nist.gov/800-63-3/sp800-63b.html) - Digital Identity Guidelines
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [Python `secrets` Module Documentation](https://docs.python.org/3/library/secrets.html)
- [EFF Dice-Generated Passphrases](https://www.eff.org/dice)

---

**Last Updated**: 2024
**Version**: 1.0.0

