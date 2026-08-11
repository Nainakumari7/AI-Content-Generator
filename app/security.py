import re

def escape_user_input(text: str) -> str:
    """
    Sanitizes and wraps user input to clearly define the trust boundary
    between system instructions and user-provided parameters.
    """
    # Remove XML/HTML tags if present to prevent tag injection/wrapping escape
    sanitized = re.sub(r"<[^>]*>", "", text)
    
    # Strip carriage returns to normalize newlines
    sanitized = sanitized.replace("\r", "")
    
    # Wrap in clear delimiters to establish the boundary
    return f"[USER TOPIC START]\n{sanitized}\n[USER TOPIC END]"
