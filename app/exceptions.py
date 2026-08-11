class SecureGenAIError(Exception):
    """Base exception for Secure GenAI Content Generator."""
    pass


class ConfigurationError(SecureGenAIError):
    """Raised when environment variables or general settings are invalid."""
    pass


class SecurityValidationError(SecureGenAIError):
    """Raised when input validation or prompt injection is detected."""
    pass


class OutputValidationError(SecureGenAIError):
    """Raised when generated output fails security checks."""
    pass
