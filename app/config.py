import os
from dotenv import load_dotenv
class ConfigurationError(Exception):
    """Raised when environment variables or general settings are invalid."""
    pass


# Load environment variables from .env file
load_dotenv()

class Settings:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
        
        try:
            self.max_input_length = int(os.getenv("MAX_INPUT_LENGTH", "200"))
        except ValueError:
            self.max_input_length = 200
            
        try:
            self.max_output_length = int(os.getenv("MAX_OUTPUT_LENGTH", "5000"))
        except ValueError:
            self.max_output_length = 5000
            
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        
    def validate(self):
        """Validate configuration settings at startup. Fail safely if key is missing."""
        if not self.gemini_api_key:
            raise ConfigurationError(
                "GEMINI_API_KEY environment variable is not set. "
                "Please check your .env configuration."
            )
        return True

settings = Settings()
