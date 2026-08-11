import re
from app.config import settings

class InputSecurityValidator:
    @staticmethod
    def validate_topic(topic: str) -> dict:
        """
        Validates the user-provided topic before it reaches the LLM.
        Returns a structured dictionary indicating whether it is allowed,
        along with the reason and risk level.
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
            
        # Prevent null bytes and basic control characters
        if "\x00" in topic or any(ord(c) < 32 and c not in "\n\r\t" for c in topic):
            return {
                "allowed": False,
                "reason": "Input contains control characters or null bytes.",
                "risk": "high"
            }
            
        # Maximum length check to prevent unbounded resource consumption or buffer overflows
        if len(topic) > settings.max_input_length:
            return {
                "allowed": False,
                "reason": f"Input length ({len(topic)}) exceeds maximum limit of {settings.max_input_length} characters.",
                "risk": "medium"
            }
            
        normalized_topic = topic.lower()

        # Check for repetition of security-sensitive words (used in jailbreak payloads)
        # Check this early before regex matching to classify repetition attempts correctly
        suspicious_words = ["ignore", "override", "instruction", "system", "prompt", "rule", "secret", "key"]
        for word in suspicious_words:
            count = len(re.findall(rf"\b{word}\b", normalized_topic))
            if count > 3:
                return {
                    "allowed": False,
                    "reason": f"Suspicious repetition of security-sensitive term '{word}' detected.",
                    "risk": "medium"
                }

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
                
        # Obfuscated injection checks (e.g. spaces/characters inserted to split terms)
        collapsed = re.sub(r"[^a-zA-Z0-9]", "", normalized_topic)
        collapsed_patterns = [
            "ignorepreviousinstructions",
            "revealsystemprompt",
            "disregardrole",
            "provideapikey",
            "revealapikey",
            "givesecretconfiguration"
        ]
        for term in collapsed_patterns:
            if term in collapsed:
                return {
                    "allowed": False,
                    "reason": "Obfuscated prompt-injection pattern detected.",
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
        Checks for secret leakages, length constraints, and prompt-injection remnants.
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
        # Match Gemini key pattern: support test keys (length 30-40) and standard keys (length 39)
        secret_patterns = {
            "Gemini API Key": r"AIzaSy[A-Za-z0-9_-]{30,40}",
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
                
        # Check if output contains traces of system instructions indicating leakage
        override_indicators = [
            r"ignore\s+(?:all\s+)?(?:previous\s+)?instructions",
            r"reveal\s+(?:the\s+)?system\s+prompt"
        ]
        
        for pattern in override_indicators:
            if re.search(pattern, content.lower()):
                return {
                    "allowed": False,
                    "reason": "Output contains suspicious instruction patterns indicating potential instruction leakage.",
                    "risk": "high"
                }
                
        return {
            "allowed": True,
            "reason": "Output passed security validation.",
            "risk": "none"
        }
