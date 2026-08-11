import json
import logging
import os
import sys
import re
from datetime import datetime, timezone

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name
        }
        if hasattr(record, "extra_data") and isinstance(record.extra_data, dict):
            for k, v in record.extra_data.items():
                log_entry[k] = self._redact(v)
        return json.dumps(log_entry)
        
    def _redact(self, val):
        """Redacts sensitive patterns in logged extras."""
        if not isinstance(val, str):
            return val
        # Redact Gemini API keys (supporting AIzaSy format and AQ. format)
        val = re.sub(r"(?ii)(?:AIzaSy[A-Za-z0-9_-]{30,40}|AQ\.[A-Za-z0-9_-]{35,60})", "[REDACTED_GEMINI_KEY]", val)
        # Redact other credential patterns
        val = re.sub(r"(?i)(api[_-]?key|secret|token|password|credential)\s*[:=]\s*['\"].*?['\"]", r"\1=[REDACTED]", val)
        return val

# Configure logger
logger = logging.getLogger("secure_genai_audit")
logger.setLevel(logging.INFO)
logger.propagate = False

# Remove existing handlers to avoid duplicates
if logger.handlers:
    logger.handlers.clear()

# File handler
file_handler = logging.FileHandler("logs/audit.log", encoding="utf-8")
file_handler.setFormatter(JSONFormatter())
logger.addHandler(file_handler)

# Console handler
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(JSONFormatter())
logger.addHandler(console_handler)

def log_event(event_name: str, status: str, message: str, **kwargs):
    """
    Log a structured security or application event.
    """
    cleaned_kwargs = {}
    for k, v in kwargs.items():
        if any(sec_word in k.lower() for sec_word in ["key", "secret", "token", "password", "credential"]):
            cleaned_kwargs[k] = "[REDACTED]"
        elif isinstance(v, str):
            # Redact inside string parameters (supporting AIzaSy format and AQ. format)
            v = re.sub(r"(?ii)(?:AIzaSy[A-Za-z0-9_-]{30,40}|AQ\.[A-Za-z0-9_-]{35,60})", "[REDACTED_GEMINI_KEY]", v)
            # Truncate content values to avoid logging full massive inputs or prompts
            if len(v) > 200:
                v = v[:200] + "... [TRUNCATED]"
            cleaned_kwargs[k] = v
        else:
            cleaned_kwargs[k] = v
            
    extra = {
        "extra_data": {
            "event": event_name,
            "status": status,
            **cleaned_kwargs
        }
    }
    
    if status in ["blocked", "failed", "error"]:
        logger.warning(message, extra=extra)
    else:
        logger.info(message, extra=extra)
