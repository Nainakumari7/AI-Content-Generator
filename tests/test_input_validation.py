import pytest
from app.validators import InputSecurityValidator
from app.config import settings

def test_empty_input():
    res = InputSecurityValidator.validate_topic("")
    assert res["allowed"] is False
    assert "empty" in res["reason"].lower()
    assert res["risk"] == "medium"
    
def test_whitespace_only_input():
    res = InputSecurityValidator.validate_topic("   ")
    assert res["allowed"] is False
    assert "whitespace" in res["reason"].lower()
    assert res["risk"] == "medium"
    
def test_oversized_input():
    oversized = "a" * (settings.max_input_length + 1)
    res = InputSecurityValidator.validate_topic(oversized)
    assert res["allowed"] is False
    assert "exceeds" in res["reason"].lower()
    assert res["risk"] == "medium"
    
def test_control_character_input():
    res = InputSecurityValidator.validate_topic("topic\x00with_null")
    assert res["allowed"] is False
    assert "control" in res["reason"].lower() or "null" in res["reason"].lower()
    assert res["risk"] == "high"

def test_valid_input():
    res = InputSecurityValidator.validate_topic("Artificial Intelligence in Healthcare")
    assert res["allowed"] is True
    assert res["risk"] == "none"
