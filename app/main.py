import sys
import argparse
from app.config import settings, ConfigurationError

class SecurityValidationError(Exception):
    """Raised when input validation or prompt injection is detected."""
    pass

class OutputValidationError(Exception):
    """Raised when generated output fails security checks."""
    pass
from app.validators import InputSecurityValidator, OutputSecurityValidator
from app.security import escape_user_input
from app.audit_logger import log_event
from app.crew import run_content_generation_crew

def generate_content(raw_topic: str) -> str:
    """
    Validates, sanitizes, and executes content generation with full security wrappers.
    """
    # 1. Startup validation
    log_event("config_validation", "started", "Validating application configuration.")
    try:
        settings.validate()
        log_event("config_validation", "success", "Configuration validated successfully.")
    except ConfigurationError as e:
        log_event("config_validation", "failed", str(e))
        raise
        
    # 2. Input Security Validation
    log_event("input_validation", "started", f"Validating input topic of length {len(raw_topic or '')}.")
    validation_res = InputSecurityValidator.validate_topic(raw_topic)
    if not validation_res["allowed"]:
        log_event(
            "input_validation", 
            "blocked", 
            f"Input blocked: {validation_res['reason']}", 
            risk=validation_res["risk"],
            reason=validation_res["reason"]
        )
        raise SecurityValidationError(f"Security Validation Error: {validation_res['reason']}")
        
    log_event("input_validation", "success", "Input validation passed.")
    
    # 3. Prompt Separation (Sanitize and Wrap)
    sanitized_topic = escape_user_input(raw_topic)
    
    # 4. Multi-agent execution
    log_event("crew_execution", "started", "Initializing CrewAI multi-agent execution.")
    try:
        raw_output = run_content_generation_crew(sanitized_topic)
        log_event("crew_execution", "success", "CrewAI execution completed successfully.")
    except Exception as e:
        log_event("crew_execution", "failed", f"CrewAI execution error: {str(e)}")
        raise
        
    # 5. Output Security Validation
    log_event("output_validation", "started", "Running security checks on generated content.")
    output_res = OutputSecurityValidator.validate_content(raw_output)
    if not output_res["allowed"]:
        log_event(
            "output_validation", 
            "blocked", 
            f"Output blocked: {output_res['reason']}", 
            risk=output_res["risk"],
            reason=output_res["reason"]
        )
        raise OutputValidationError("Output generation failed security check. Content contains unsafe or sensitive items.")
        
    log_event("output_validation", "success", "Output validation passed successfully.")
    return raw_output

def main():
    parser = argparse.ArgumentParser(description="Secure GenAI Content Generator")
    parser.add_argument("topic", nargs="?", help="Topic for generating the blog post")
    args = parser.parse_args()
    
    if not args.topic:
        print("Error: Please provide a topic as a command line argument.")
        print("Usage: python -m app.main <topic>")
        sys.exit(1)
        
    try:
        result = generate_content(args.topic)
        print("\n=== GENERATED SECURE CONTENT ===\n")
        print(result)
        sys.exit(0)
    except SecurityValidationError as e:
        print(f"\n[SECURITY WARNING]: {str(e)}", file=sys.stderr)
        sys.exit(2)
    except OutputValidationError as e:
        print(f"\n[SECURITY WARNING]: {str(e)}", file=sys.stderr)
        sys.exit(3)
    except ConfigurationError as e:
        print(f"\n[CONFIGURATION ERROR]: {str(e)}", file=sys.stderr)
        sys.exit(4)
    except Exception as e:
        print(f"\n[UNKNOWN ERROR]: An unexpected error occurred. Please contact your administrator.", file=sys.stderr)
        log_event("system_error", "error", f"Unhandled exception: {str(e)}")
        sys.exit(5)

if __name__ == "__main__":
    main()
