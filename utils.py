"""
Production-Grade Page Interaction Capture Tool
Utilities Module - Helper functions and common operations
"""

import hashlib
import json
import time
import re
from typing import Dict, Any, Optional, List
from datetime import datetime
from urllib.parse import urlparse
import logging


class Logger:
    """Custom logger with verbosity control"""
    
    def __init__(self, verbosity: str = "normal", log_file: Optional[str] = None):
        self.verbosity = verbosity
        self.log_file = log_file
        self.start_time = time.time()
        
        # Setup file logging if requested
        if log_file:
            logging.basicConfig(
                filename=log_file,
                level=logging.DEBUG,
                format='%(asctime)s - %(levelname)s - %(message)s'
            )
    
    def _should_log(self, level: str) -> bool:
        """Determine if message should be logged based on verbosity"""
        levels = {
            "minimal": ["error"],
            "normal": ["error", "info", "success"],
            "detailed": ["error", "info", "success", "detail"],
            "debug": ["error", "info", "success", "detail", "debug"]
        }
        return level in levels.get(self.verbosity, ["error", "info"])
    
    def _format_time(self) -> str:
        """Format elapsed time"""
        elapsed = time.time() - self.start_time
        return f"[{elapsed:.1f}s]"
    
    def error(self, msg: str, indent: int = 0):
        """Log error message"""
        if self._should_log("error"):
            prefix = "  " * indent
            print(f"{prefix}❌ {msg}")
            if self.log_file:
                logging.error(f"{prefix}{msg}")
    
    def info(self, msg: str, indent: int = 0):
        """Log info message"""
        if self._should_log("info"):
            prefix = "  " * indent
            print(f"{prefix}📋 {msg}")
            if self.log_file:
                logging.info(f"{prefix}{msg}")
    
    def success(self, msg: str, indent: int = 0):
        """Log success message"""
        if self._should_log("success"):
            prefix = "  " * indent
            print(f"{prefix}✓ {msg}")
            if self.log_file:
                logging.info(f"{prefix}{msg}")
    
    def detail(self, msg: str, indent: int = 0):
        """Log detailed message"""
        if self._should_log("detail"):
            prefix = "  " * indent
            print(f"{prefix}  {msg}")
            if self.log_file:
                logging.debug(f"{prefix}{msg}")
    
    def debug(self, msg: str, indent: int = 0):
        """Log debug message"""
        if self._should_log("debug"):
            prefix = "  " * indent
            print(f"{prefix}🔍 {msg}")
            if self.log_file:
                logging.debug(f"{prefix}{msg}")
    
    def section(self, msg: str):
        """Log section header"""
        if self._should_log("info"):
            print(f"\n{'=' * 70}")
            print(f"📸 {msg}")
            print('=' * 70)
            if self.log_file:
                logging.info(f"\n{'=' * 70}\n{msg}\n{'=' * 70}")
    
    def skip(self, msg: str, indent: int = 0):
        """Log skipped item"""
        if self._should_log("detail"):
            prefix = "  " * indent
            print(f"{prefix}⊗ Skipped: {msg}")
            if self.log_file:
                logging.debug(f"{prefix}Skipped: {msg}")


class ElementIdentifier:
    """Generate stable identifiers for DOM elements"""
    
    @staticmethod
    def create_hash(data: str) -> str:
        """Create MD5 hash of data"""
        return hashlib.md5(data.encode()).hexdigest()
    
    @staticmethod
    def element_to_hash(element_data: Dict[str, Any]) -> str:
        """Create stable hash from element data"""
        # Use attributes that don't change with position
        stable_data = {
            'tag': element_data.get('tag', ''),
            'id': element_data.get('id', ''),
            'classes': element_data.get('classes', ''),
            'text': element_data.get('text', '')[:100],
            'aria_label': element_data.get('ariaLabel', ''),
            'role': element_data.get('role', '')
        }
        return ElementIdentifier.create_hash(json.dumps(stable_data, sort_keys=True))


class URLAnalyzer:
    """Analyze and categorize URLs"""
    
    def __init__(self, base_url: str):
        self.base_domain = urlparse(base_url).netloc
        self.base_url = base_url
    
    def is_external(self, url: str) -> bool:
        """Check if URL is external to the base domain"""
        if not url:
            return False
        
        try:
            parsed = urlparse(url)
            if not parsed.netloc:  # Relative URL
                return False
            return parsed.netloc != self.base_domain
        except:
            return False
    
    def is_anchor_only(self, url: str) -> bool:
        """Check if URL is just an anchor (#section)"""
        if not url:
            return False
        return url.startswith('#')
    
    def is_javascript(self, url: str) -> bool:
        """Check if URL is javascript protocol"""
        if not url:
            return False
        return url.strip().lower().startswith('javascript:')
    
    def is_special_protocol(self, url: str) -> bool:
        """Check if URL uses special protocol (mailto, tel, sms, etc)"""
        if not url:
            return False
        special_protocols = ('mailto:', 'tel:', 'sms:', 'fax:', 'callto:')
        return url.strip().lower().startswith(special_protocols)
    
    def is_file_download(self, url: str, extensions: tuple) -> bool:
        """Check if URL points to a downloadable file"""
        if not url:
            return False
        
        parsed = urlparse(url.lower())
        path = parsed.path
        
        return any(path.endswith(ext) for ext in extensions)
    
    def categorize_url(self, url: str, file_extensions: tuple) -> str:
        """Categorize URL type"""
        if not url or url == '' or url == '/':
            return 'empty'
        
        if self.is_anchor_only(url):
            return 'anchor'
        
        if self.is_javascript(url):
            return 'javascript'
        
        if self.is_special_protocol(url):
            return 'special_protocol'
        
        if self.is_file_download(url, file_extensions):
            return 'file_download'
        
        if self.is_external(url):
            return 'external'
        
        return 'internal'


class FileNameSanitizer:
    """Sanitize filenames for safe file system usage"""
    
    @staticmethod
    def sanitize(text: str, max_length: int = 50) -> str:
        """Sanitize text for use in filename"""
        if not text:
            return "unnamed"
        
        # Remove or replace unsafe characters
        safe_text = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', text)
        
        # Remove multiple spaces/underscores
        safe_text = re.sub(r'[\s_]+', '_', safe_text)
        
        # Remove leading/trailing underscores and spaces
        safe_text = safe_text.strip('_').strip()
        
        # Limit length
        if len(safe_text) > max_length:
            safe_text = safe_text[:max_length]
        
        # Ensure it's not empty
        if not safe_text:
            return "unnamed"
        
        return safe_text
    
    @staticmethod
    def create_filename(prefix: str, text: str, extension: str = "png") -> str:
        """Create a complete filename with timestamp"""
        timestamp = int(time.time() * 1000)
        sanitized_text = FileNameSanitizer.sanitize(text)
        return f"{timestamp}_{prefix}_{sanitized_text}.{extension}"


class StateHasher:
    """Create hashes of page state for duplicate detection"""
    
    @staticmethod
    def hash_visual_state(state_data: Dict[str, Any]) -> str:
        """Create hash from visual state data"""
        try:
            # Sort and serialize
            state_json = json.dumps(state_data, sort_keys=True)
            return hashlib.md5(state_json.encode()).hexdigest()
        except:
            return str(time.time())
    
    @staticmethod
    def hash_screenshot(screenshot_path: str) -> Optional[str]:
        """Create hash from screenshot file (for image-based deduplication)"""
        try:
            from PIL import Image
            import hashlib
            
            with Image.open(screenshot_path) as img:
                # Resize to thumbnail for faster hashing
                img.thumbnail((100, 100))
                img_bytes = img.tobytes()
                return hashlib.md5(img_bytes).hexdigest()
        except:
            return None


class PerformanceMonitor:
    """Monitor performance and resource usage"""
    
    def __init__(self, max_time: int = 0, max_memory_mb: int = 0):
        self.start_time = time.time()
        self.max_time = max_time
        self.max_memory_mb = max_memory_mb
        self.operation_times = []
    
    def check_time_limit(self) -> bool:
        """Check if time limit exceeded"""
        if self.max_time <= 0:
            return True
        
        elapsed = time.time() - self.start_time
        return elapsed < self.max_time
    
    def check_memory_limit(self) -> bool:
        """Check if memory limit exceeded"""
        if self.max_memory_mb <= 0:
            return True
        
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            memory_mb = process.memory_info().rss / 1024 / 1024
            
            return memory_mb < self.max_memory_mb
        except:
            return True  # If can't check, assume OK
    
    def is_within_limits(self) -> tuple[bool, str]:
        """Check all limits"""
        if not self.check_time_limit():
            elapsed = time.time() - self.start_time
            return False, f"Time limit exceeded: {elapsed:.0f}s > {self.max_time}s"
        
        if not self.check_memory_limit():
            try:
                import psutil
                import os
                process = psutil.Process(os.getpid())
                memory_mb = process.memory_info().rss / 1024 / 1024
                return False, f"Memory limit exceeded: {memory_mb:.0f}MB > {self.max_memory_mb}MB"
            except:
                pass
        
        return True, ""
    
    def track_operation(self, duration: float):
        """Track operation duration"""
        self.operation_times.append(duration)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        if not self.operation_times:
            return {}
        
        return {
            'total_time': time.time() - self.start_time,
            'total_operations': len(self.operation_times),
            'avg_operation_time': sum(self.operation_times) / len(self.operation_times),
            'min_operation_time': min(self.operation_times),
            'max_operation_time': max(self.operation_times)
        }


class RetryHandler:
    """Handle retries with exponential backoff"""
    
    def __init__(self, max_retries: int = 3, base_wait: float = 1.0):
        self.max_retries = max_retries
        self.base_wait = base_wait
    
    def execute_with_retry(self, func, *args, **kwargs):
        """Execute function with retry logic"""
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    wait_time = self.base_wait * (2 ** attempt)
                    time.sleep(wait_time)
        
        raise last_exception


class MetadataCollector:
    """Collect and organize metadata"""
    
    def __init__(self):
        self.metadata = {
            'capture_info': {
                'start_time': datetime.now().isoformat(),
                'end_time': None,
                'duration_seconds': None
            },
            'statistics': {
                'total_interactions_discovered': 0,
                'total_interactions_processed': 0,
                'total_screenshots': 0,
                'total_duplicates_skipped': 0,
                'total_navigation_skipped': 0,
                'total_errors': 0
            },
            'screenshots': [],
            'errors': []
        }
        self.start_time = time.time()
    
    def add_screenshot(self, screenshot_data: Dict[str, Any]):
        """Add screenshot metadata"""
        self.metadata['screenshots'].append(screenshot_data)
        self.metadata['statistics']['total_screenshots'] += 1
    
    def add_error(self, error_data: Dict[str, Any]):
        """Add error information"""
        self.metadata['errors'].append(error_data)
        self.metadata['statistics']['total_errors'] += 1
    
    def increment_stat(self, stat_name: str, amount: int = 1):
        """Increment a statistic"""
        if stat_name in self.metadata['statistics']:
            self.metadata['statistics'][stat_name] += amount
    
    def finalize(self):
        """Finalize metadata collection"""
        self.metadata['capture_info']['end_time'] = datetime.now().isoformat()
        self.metadata['capture_info']['duration_seconds'] = time.time() - self.start_time
    
    def to_json(self) -> str:
        """Convert metadata to JSON"""
        return json.dumps(self.metadata, indent=2)
    
    def save_to_file(self, filepath: str):
        """Save metadata to JSON file"""
        with open(filepath, 'w') as f:
            f.write(self.to_json())





            with open('elements.json','w') as ptr:
                json.dump(elements,ptr,indent )
    ui = page.locator(".root-one-dropdown-btn", has_text="Areas of Focus")
    ui.first.wait_for(state="visible", timeout=10000)
    
    # Then click
    ui.first.click()

    print("Count:", ui.count())
    
    time.sleep(2)  # Wait to see the result
    ui.first.screenshot(path="ui.jpeg", type="jpeg")

    browser.close()