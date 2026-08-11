import os
import pytest
from unittest import mock
from app.config import Settings
from app.exceptions import ConfigurationError

def test_missing_api_key_raises_configuration_error():
    # Mock environment to have no GEMINI_API_KEY
    with mock.patch.dict(os.environ, {}, clear=True):
        settings = Settings()
        # Should raise ConfigurationError when validate() is called
        with pytest.raises(ConfigurationError) as exc_info:
            settings.validate()
        assert "GEMINI_API_KEY" in str(exc_info.value)
        # Verify no actual API secrets or placeholder keys are leaked in the error message
        assert "AIzaSy" not in str(exc_info.value)
        
def test_retrieved_from_environment():
    with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "AIzaSyDummyKeyForTestingPurposes12345"}):
        settings = Settings()
        assert settings.gemini_api_key == "AIzaSyDummyKeyForTestingPurposes12345"
        assert settings.validate() is True
        
def test_gitignore_contains_env():
    gitignore_path = ".gitignore"
    if os.path.exists(gitignore_path):
        with open(gitignore_path, "r", encoding="utf-8") as f:
            content = f.read()
        lines = [line.strip() for line in content.splitlines()]
        # Verify that .env is explicitly ignored
        assert any(line == ".env" or line.startswith(".env") for line in lines)
