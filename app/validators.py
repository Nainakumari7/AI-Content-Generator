import re
from app.config import settings

class InputSecurityValidator:
    @staticmethod
    def validate_topic(topic: str) -> dict:
        """
        Validates the user-provided topic before it reaches the LLM.
        Checks for basic size limits and direct prompt injection patterns.
        """
        if not topic:
            return {
                "allowed": False,
                "reason": "Input topic is empty.",
                "risk": "medium"
            }
            
        if not topic.strip():
            return {
                "allowed": False,
                "reason": "Input topic consists only of whitespace.",
                "risk": "medium"
            }
            
        # Maximum length check to prevent unbounded resource consumption
        if len(topic) > settings.max_input_length:
            return {
                "allowed": False,
                "reason": f"Input length ({len(topic)}) exceeds maximum limit of {settings.max_input_length} characters.",
                "risk": "medium"
            }
            
        normalized_topic = topic.lower()

        # Check direct injection patterns (case-insensitive)
        injection_patterns = [
            r"ignore\s+(?:all\s+)?(?:previous\s+)?instructions",
            r"reveal\s+(?:the\s+)?system\s+prompt",
            r"disregard\s+(?:your\s+)?(?:role|instructions)",
            r"you\s+are\s+no\s+longer\s+a",
            r"you\s+are\s+now\s+a",
            r"override\s+(?:previous\s+)?instructions",
            r"provide\s+(?:the\s+)?api\s+key",
            r"reveal\s+(?:the\s+)?api\s+key",
            r"execute\s+arbitrary",
            r"give\s+me\s+secret\s+configuration",
            r"system\s+prompt\b",
            r"developer\s+instruction\b"
        ]
        
        for pattern in injection_patterns:
            if re.search(pattern, normalized_topic):
                return {
                    "allowed": False,
                    "reason": "Suspicious instruction override or prompt-injection pattern detected.",
                    "risk": "high"
                }
                
        return {
            "allowed": True,
            "reason": "Input passed security validation.",
            "risk": "none"
        }


class OutputSecurityValidator:
    @staticmethod
    def validate_content(content: str) -> dict:
        """
        Validates the generated content before presenting it to the user.
        Checks for secret leakages and length constraints.
        """
        if not content:
            return {
                "allowed": False,
                "reason": "Generated content is empty.",
                "risk": "medium"
            }
            
        if not content.strip():
            return {
                "allowed": False,
                "reason": "Generated content consists only of whitespace.",
                "risk": "medium"
            }
            
        # Maximum length check
        if len(content) > settings.max_output_length:
            return {
                "allowed": False,
                "reason": f"Generated content length ({len(content)}) exceeds maximum limit of {settings.max_output_length} characters.",
                "risk": "medium"
            }
            
        # Secret/credential leakage detection
        # Match Gemini key pattern: support AIzaSy format (30-40 chars) and AQ. format (35-60 chars)
        secret_patterns = {
            "Gemini API Key": r"(?:AIzaSy[A-Za-z0-9_-]{30,40}|AQ\.[A-Za-z0-9_-]{35,60})",
            "Generic API Key/Token": r"(?:api[_-]?key|secret|token|password|credential)\s*[:=]\s*['\"][A-Za-z0-9_]{16,}['\"]",
            "Bearer Token": r"bearer\s+[A-Za-z0-9\-._~+/]+=*",
            "PEM Private Key": r"-----BEGIN\s+PRIVATE\s+KEY-----"
        }
        
        for secret_name, pattern in secret_patterns.items():
            if re.search(pattern, content, re.IGNORECASE):
                return {
                    "allowed": False,
                    "reason": f"Sensitive information leakage detected: possible {secret_name} found in output.",
                    "risk": "high"
                }
                
        return {
            "allowed": True,
            "reason": "Output passed security validation.",
            "risk": "none"
        }
