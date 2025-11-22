from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add web directory to path to import app
sys.path.insert(0, str(Path(__file__).parent.parent / "web"))

from app import app

client = TestClient(app)

def test_read_main():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_generate_password_default():
    response = client.post("/api/password", json={})
    assert response.status_code == 200
    data = response.json()
    assert "passwords" in data
    assert "analysis" in data
    assert len(data["passwords"]) == 1
    assert len(data["passwords"][0]) == 16  # Default length

def test_generate_password_custom():
    payload = {
        "length": 20,
        "count": 5,
        "include_lowercase": True,
        "include_uppercase": True,
        "include_digits": True,
        "include_symbols": False
    }
    response = client.post("/api/password", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["passwords"]) == 5
    assert len(data["passwords"][0]) == 20
    # Check that no symbols are present
    import string
    for pwd in data["passwords"]:
        assert not any(c in string.punctuation for c in pwd)

def test_generate_password_preset():
    payload = {"preset": "human"}
    response = client.post("/api/password", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["passwords"]) == 1
    # Human preset should not have ambiguous characters
    ambiguous_chars = "lO01|;:,.<>"
    for pwd in data["passwords"]:
        assert not any(c in ambiguous_chars for c in pwd)

def test_generate_passphrase():
    payload = {
        "words": 5,
        "separator": "_",
        "capitalize": True,
        "count": 2
    }
    response = client.post("/api/passphrase", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["passphrases"]) == 2
    assert len(data["analysis"]) == 2
    
    phrase = data["passphrases"][0]
    assert "_" in phrase
    assert len(phrase.split("_")) == 5
    # Check capitalization (first char of first word should be upper)
    assert phrase[0].isupper()

def test_invalid_password_request():
    payload = {"length": -5}  # Invalid length
    response = client.post("/api/password", json=payload)
    assert response.status_code == 422  # Validation error

def test_invalid_preset():
    payload = {"preset": "nonexistent"}
    response = client.post("/api/password", json=payload)
    assert response.status_code == 400
