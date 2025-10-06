"""Input validation and sanitization utilities."""

import re
import html
from typing import Any, Union, Optional
from urllib.parse import urlparse


class SecurityError(Exception):
    """Raised when input fails security validation."""
    pass


class InputValidator:
    """Secure input validation and sanitization utilities."""
    
    # Dangerous patterns to detect
    SCRIPT_PATTERN = re.compile(r'<script[^>]*>.*?</script>', re.IGNORECASE | re.DOTALL)
    HTML_TAG_PATTERN = re.compile(r'<[^>]+>')
    SQL_INJECTION_PATTERNS = [
        re.compile(r'\b(union|select|insert|update|delete|drop|create|alter)\b', re.IGNORECASE),
        re.compile(r'[\'";]'),  # Common SQL injection characters
    ]
    
    @staticmethod
    def sanitize_string(value: Any, max_length: int = 1000) -> str:
        """Sanitize string input for safe processing."""
        if value is None:
            return ""
        
        if not isinstance(value, str):
            value = str(value)
        
        # Limit length to prevent DoS
        if len(value) > max_length:
            value = value[:max_length]
        
        # HTML escape to prevent XSS
        value = html.escape(value)
        
        # Remove script tags
        value = InputValidator.SCRIPT_PATTERN.sub('', value)
        
        # Remove remaining HTML tags
        value = InputValidator.HTML_TAG_PATTERN.sub('', value)
        
        return value.strip()
    
    @staticmethod
    def validate_number_input(value: str) -> bool:
        """Validate number input string."""
        if not value or not isinstance(value, str):
            return False
        
        # Check for SQL injection patterns
        for pattern in InputValidator.SQL_INJECTION_PATTERNS:
            if pattern.search(value):
                raise SecurityError("Potentially malicious input detected")
        
        # Only allow digits, commas, spaces, and hyphens
        if not re.match(r'^[\d,\s\-]+$', value):
            return False
        
        return True
    
    @staticmethod
    def validate_filename(filename: str) -> str:
        """Validate and sanitize filename."""
        if not filename or not isinstance(filename, str):
            raise SecurityError("Invalid filename")
        
        # Remove path traversal attempts
        filename = filename.replace('..', '').replace('/', '').replace('\\', '')
        
        # Only allow safe characters
        filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
        
        # Ensure it's not empty after sanitization
        if not filename:
            raise SecurityError("Filename became empty after sanitization")
        
        # Limit length
        if len(filename) > 255:
            filename = filename[:255]
        
        return filename
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format and safety."""
        if not url or not isinstance(url, str):
            return False
        
        try:
            parsed = urlparse(url)
            
            # Must have scheme and netloc
            if not parsed.scheme or not parsed.netloc:
                return False
            
            # Only allow safe schemes
            if parsed.scheme.lower() not in ('http', 'https'):
                return False
            
            # Check for dangerous domains (could be expanded)
            dangerous_domains = ['localhost', '127.0.0.1', '0.0.0.0']
            if parsed.netloc.lower() in dangerous_domains:
                return False
            
            return True
            
        except Exception:
            return False
    
    @staticmethod
    def validate_integer(value: Any, min_val: Optional[int] = None, max_val: Optional[int] = None) -> int:
        """Validate and convert to integer with bounds checking."""
        try:
            int_val = int(value)
            
            if min_val is not None and int_val < min_val:
                raise ValueError(f"Value {int_val} is below minimum {min_val}")
            
            if max_val is not None and int_val > max_val:
                raise ValueError(f"Value {int_val} is above maximum {max_val}")
            
            return int_val
            
        except (ValueError, TypeError) as e:
            raise SecurityError(f"Invalid integer value: {e}")
    
    @staticmethod
    def validate_plate_number(number: Union[str, int]) -> int:
        """Validate a plate number specifically."""
        try:
            if isinstance(number, str):
                # Validate string first
                if not InputValidator.validate_number_input(number):
                    raise SecurityError("Invalid plate number format")
                number = int(number)
            
            # Validate range (5-6 digits)
            if not (10000 <= number <= 999999):
                raise SecurityError("Plate number must be 5-6 digits")
            
            return number
            
        except ValueError:
            raise SecurityError("Plate number must be a valid integer")
    
    @staticmethod
    def check_rate_limit(key: str, max_requests: int = 60, window_seconds: int = 60) -> bool:
        """Simple rate limiting check (placeholder for more sophisticated implementation)."""
        # In a real implementation, this would check against a proper rate limiting store
        # For now, we'll return True and rely on the adapter's rate limiting
        return True