#!/usr/bin/env python3
"""
Minimal web interface for the secure password generator.

Security note: Generated passwords are never logged, stored, or transmitted.
They are only sent to the client in the HTTP response.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from password_generator.core import (
    generate_passwords,
    analyze_password,
)
from password_generator.charsets import get_charset, LOWERCASE, UPPERCASE, DIGITS, SYMBOLS
from password_generator.presets import get_preset
from password_generator.validation import validate_config, ValidationError
from password_generator.passphrase import generate_passphrase, calculate_passphrase_entropy, WORDS


app = FastAPI(
    title="Secure Password Generator",
    description="Professional-grade secure password generator API",
    version="1.0.0",
)

# CORS middleware for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_path = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


class PasswordRequest(BaseModel):
    length: int = Field(default=16, ge=1, le=256)
    count: int = Field(default=1, ge=1, le=100)
    include_lowercase: bool = True
    include_uppercase: bool = True
    include_digits: bool = True
    include_symbols: bool = True
    exclude_ambiguous: bool = False
    preset: Optional[str] = None
    force_weak: bool = False


class PassphraseRequest(BaseModel):
    words: int = Field(default=4, ge=1, le=20)
    separator: str = "-"
    capitalize: bool = False
    count: int = Field(default=1, ge=1, le=100)


class PasswordResponse(BaseModel):
    passwords: List[str]
    analysis: List[dict]


class PassphraseResponse(BaseModel):
    passphrases: List[str]
    analysis: List[dict]


@app.get("/")
async def root():
    """Serve the main HTML interface."""
    return FileResponse(static_path / "index.html")


@app.post("/api/password", response_model=PasswordResponse)
async def api_generate_password(request: PasswordRequest):
    """API endpoint for password generation."""
    # Apply preset if specified
    if request.preset:
        try:
            config = get_preset(request.preset.lower())
            include_lowercase = config.include_lowercase and request.include_lowercase
            include_uppercase = config.include_uppercase and request.include_uppercase
            include_digits = config.include_digits and request.include_digits
            include_symbols = config.include_symbols and request.include_symbols
            exclude_ambiguous = request.exclude_ambiguous or config.exclude_ambiguous
            length = request.length if request.length != 16 else config.length
            min_entropy = config.min_entropy
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    else:
        include_lowercase = request.include_lowercase
        include_uppercase = request.include_uppercase
        include_digits = request.include_digits
        include_symbols = request.include_symbols
        exclude_ambiguous = request.exclude_ambiguous
        length = request.length
        min_entropy = 50.0
    
    # Validate configuration
    try:
        validate_config(
            length=length,
            include_lowercase=include_lowercase,
            include_uppercase=include_uppercase,
            include_digits=include_digits,
            include_symbols=include_symbols,
            exclude_ambiguous=exclude_ambiguous,
            min_entropy=min_entropy,
            force_weak=request.force_weak,
        )
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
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
        raise HTTPException(status_code=400, detail=str(e))
    
    # Determine required character sets
    required_lowercase = LOWERCASE if include_lowercase else None
    required_uppercase = UPPERCASE if include_uppercase else None
    required_digits = DIGITS if include_digits else None
    required_symbols = SYMBOLS if include_symbols else None
    
    # Generate passwords
    try:
        passwords = generate_passwords(
            count=request.count,
            length=length,
            charset=charset,
            ensure_all_types=True,
            required_lowercase=required_lowercase,
            required_uppercase=required_uppercase,
            required_digits=required_digits,
            required_symbols=required_symbols,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating passwords: {str(e)}")
    
    # Analyze each password
    charset_size = len(charset)
    analysis_list = [
        {
            "length": analysis["length"],
            "charset_size": analysis["charset_size"],
            "entropy": analysis["entropy"],
            "strength": analysis["strength"].value,
        }
        for analysis in [analyze_password(pwd, charset_size) for pwd in passwords]
    ]
    
    return PasswordResponse(passwords=passwords, analysis=analysis_list)


@app.post("/api/passphrase", response_model=PassphraseResponse)
async def api_generate_passphrase(request: PassphraseRequest):
    """API endpoint for passphrase generation."""
    try:
        passphrases = [
            generate_passphrase(
                num_words=request.words,
                separator=request.separator,
                capitalize=request.capitalize,
            )
            for _ in range(request.count)
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating passphrases: {str(e)}")
    
    # Analyze each passphrase
    analysis_list = []
    for phrase in passphrases:
        entropy = calculate_passphrase_entropy(request.words, len(WORDS))
        
        # Classify strength
        if entropy < 50:
            strength = "Weak"
        elif entropy < 80:
            strength = "Acceptable"
        elif entropy < 128:
            strength = "Strong"
        else:
            strength = "Robust"
        
        analysis_list.append({
            "words": request.words,
            "entropy": entropy,
            "strength": strength,
        })
    
    return PassphraseResponse(passphrases=passphrases, analysis=analysis_list)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
