import os
from pathlib import Path

class Settings:
    """Global configuration settings"""
    
    # Base paths
    BASE_DIR = Path(__file__).parent.parent
    TEMPLATES_DIR = BASE_DIR / "templates"
    OUTPUTS_DIR = BASE_DIR / "outputs"
    ASSETS_DIR = BASE_DIR / "assets"
    
    # Ensure directories exist
    OUTPUTS_DIR.mkdir(exist_ok=True)
    TEMPLATES_DIR.mkdir(exist_ok=True)
    (TEMPLATES_DIR / "html").mkdir(exist_ok=True)
    ASSETS_DIR.mkdir(exist_ok=True)
    
    # Company information
    COMPANY_NAME = "ABC Engineering Pvt Ltd"
    COMPANY_ADDRESS = "123 Street, City, State"
    
    # Document settings
    DEFAULT_AUTHOR = "System Generated"
    DEFAULT_PAGE_SIZE = "A4"
    DEFAULT_MARGIN = "2cm"
    
    # Gemini API settings
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = "gemini-2.5-flash"
    
    # File size limits
    MAX_FILE_SIZE_MB = 50
    
    @classmethod
    def get_output_path(cls, filename):
        """Get full output path for a file"""
        return cls.OUTPUTS_DIR / filename
    
    @classmethod
    def get_template_path(cls, template_name):
        """Get full template path"""
        return cls.TEMPLATES_DIR / template_name