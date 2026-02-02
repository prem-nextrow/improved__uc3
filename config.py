"""
Production-Grade Page Interaction Capture Tool
Configuration Module - All settings centralized
"""

from dataclasses import dataclass
from typing import Literal


@dataclass
class CaptureConfig:
    """Centralized configuration for interaction capture"""
    
    MAX_INTERACTIONS: int = 1000

    MAX_DEPTH: int = 3
    
    MAX_BREADTH: int = 20
    
    SCROLL_STEP: int = 500
    

    MIN_ELEMENT_WIDTH: int = 5
    MIN_ELEMENT_HEIGHT: int = 5
    
    MIN_OPACITY: float = 0.1
    

    HEADER_THRESHOLD: int = 200
    

    FOOTER_THRESHOLD_FROM_BOTTOM: int = 500
    
 
    SCROLL_WAIT: float = 0.5
    
    # Wait after interaction for effects to complete
    INTERACTION_WAIT: float = 1.5
    
    # Wait for animations/transitions to complete
    ANIMATION_WAIT: float = 0.5
    
    # Wait for element to be stable before interaction
    STABILITY_WAIT: float = 0.3
    
    # Wait after page load for initial render
    PAGE_LOAD_WAIT: float = 2.0
    
    # Wait after closing menus
    MENU_CLOSE_WAIT: float = 0.5
    
    # Wait before taking screenshot
    SCREENSHOT_WAIT: float = 0.3
    
    # ==================== CAROUSEL SETTINGS ====================
    
    # Maximum slides to capture per carousel
    MAX_CAROUSEL_SLIDES: int = 15
    
    # Number of consecutive duplicate states before stopping carousel
    CAROUSEL_STUCK_THRESHOLD: int = 3
    
    # Wait between carousel slides
    CAROUSEL_SLIDE_WAIT: float = 1.5
    
    # ==================== TIMEOUT SETTINGS ====================
    
    # Timeout for individual element operations (ms)
    ELEMENT_TIMEOUT: int = 10000
    
    # Timeout for page load (ms)
    PAGE_LOAD_TIMEOUT: int = 60000
    
    # Timeout for waiting for selectors (ms)
    SELECTOR_TIMEOUT: int = 5000
    
    # Timeout for network idle (ms)
    NETWORK_IDLE_TIMEOUT: int = 30000
    
    # ==================== RETRY SETTINGS ====================
    
    # Number of retries for failed operations
    MAX_RETRIES: int = 3
    
    # Wait between retries (seconds)
    RETRY_WAIT: float = 1.0
    
    # ==================== FILTERING SETTINGS ====================
    
    # How to handle external links: "skip", "capture", "log"
    EXTERNAL_LINKS_ACTION: Literal["skip", "capture", "log"] = "skip"
    
    # How to handle file downloads: "skip", "capture", "log"
    FILE_DOWNLOADS_ACTION: Literal["skip", "capture", "log"] = "skip"
    
    # Skip elements with these text patterns (case-insensitive)
    SKIP_TEXT_PATTERNS: list = None
    
    # File extensions to skip
    SKIP_FILE_EXTENSIONS: tuple = ('.pdf', '.doc', '.docx', '.xls', '.xlsx', 
                                    '.zip', '.rar', '.tar', '.gz')
    
    # ==================== OUTPUT SETTINGS ====================
    
    # Screenshot format
    SCREENSHOT_FORMAT: Literal["png", "jpg"] = "png"
    
    # Screenshot quality (for jpg)
    SCREENSHOT_QUALITY: int = 90
    
    # Take full page screenshots
    FULL_PAGE_SCREENSHOTS: bool = True
    
    # Generate PDF report
    GENERATE_PDF: bool = True
    
    # Generate JSON metadata
    GENERATE_JSON_METADATA: bool = True
    
    # Organize screenshots in subfolders
    ORGANIZE_BY_TYPE: bool = True
    
    # ==================== LOGGING SETTINGS ====================
    
    # Verbosity level: "minimal", "normal", "detailed", "debug"
    VERBOSITY: Literal["minimal", "normal", "detailed", "debug"] = "normal"
    
    # Create separate log file
    CREATE_LOG_FILE: bool = True
    
    # Log file name
    LOG_FILE_NAME: str = "capture_log.txt"
    
    # ==================== BROWSER SETTINGS ====================
    
    # Browser viewport width
    VIEWPORT_WIDTH: int = 1920
    
    # Browser viewport height
    VIEWPORT_HEIGHT: int = 1080
    
    # Run browser in headless mode
    HEADLESS: bool = False
    
    # User agent string (None for default)
    USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    
    # ==================== SAFETY SETTINGS ====================
    
    # Maximum time for entire capture process (seconds, 0 = unlimited)
    MAX_EXECUTION_TIME: int = 3600  # 1 hour
    
    # Maximum memory usage (MB, 0 = unlimited)
    MAX_MEMORY_MB: int = 2048  # 2GB
    
    # Stop if too many errors occur
    MAX_CONSECUTIVE_ERRORS: int = 10
    
    # ==================== ADVANCED SETTINGS ====================
    
    # Try to detect and handle infinite scrolling
    HANDLE_INFINITE_SCROLL: bool = True
    
    # Maximum infinite scroll iterations
    MAX_INFINITE_SCROLL_ITERATIONS: int = 10
    
    # Try to detect and close cookie banners automatically
    AUTO_DISMISS_POPUPS: bool = True
    
    # Handle lazy-loaded images
    WAIT_FOR_LAZY_IMAGES: bool = True
    
    # Detect and handle shadow DOM elements
    HANDLE_SHADOW_DOM: bool = True
    
    # Respect robots.txt
    RESPECT_ROBOTS_TXT: bool = False
    
    def __post_init__(self):
        """Initialize default values for mutable fields"""
        if self.SKIP_TEXT_PATTERNS is None:
            self.SKIP_TEXT_PATTERNS = []
    
    def to_dict(self) -> dict:
        """Convert config to dictionary"""
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}


# Default configuration instance
DEFAULT_CONFIG = CaptureConfig()