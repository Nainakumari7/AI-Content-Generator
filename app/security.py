def escape_user_input(text: str) -> str:
    """
    Wraps user input to clearly define the trust boundary
    between system instructions and user-provided parameters.
    """
    # Normalize newlines
    sanitized = text.replace("\r", "")
    
    # Wrap in clear delimiters to establish the boundary
    return f"[USER TOPIC START]\n{sanitized}\n[USER TOPIC END]"
