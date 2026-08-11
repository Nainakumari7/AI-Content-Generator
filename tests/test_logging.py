import json
import os
import pytest
from app.audit_logger import log_event

def test_json_audit_logging():
    test_msg = "Test event message for security review"
    # Log a dummy event with a secret parameter
    log_event(
        "test_security_event", 
        "success", 
        test_msg, 
        test_param="hello", 
        secret_key="AIzaSyDummyKeyForTestingPurposes12345"
    )
    
    log_file = "logs/audit.log"
    assert os.path.exists(log_file)
    
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    assert len(lines) > 0
    last_line = lines[-1].strip()
    
    # Parse the logged line as JSON
    data = json.loads(last_line)
    
    assert data["message"] == test_msg
    assert data["level"] == "INFO"
    assert data["event"] == "test_security_event"
    assert data["status"] == "success"
    assert data["test_param"] == "hello"
    
    # Verify the parameter containing 'key' in its name is redacted
    assert data["secret_key"] == "[REDACTED]"
    
    # Log with API key embedded in a string parameter
    log_event(
        "api_key_leak_test", 
        "success", 
        "Processing done", 
        raw_output="The key is AIzaSyDummyKeyForTestingPurposes12345"
    )
    
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    data = json.loads(lines[-1].strip())
    # Verify that the Gemini API Key pattern is redacted even within strings
    assert "[REDACTED_GEMINI_KEY]" in data["raw_output"]
    assert "AIzaSy" not in data["raw_output"]
