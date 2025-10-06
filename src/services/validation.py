"""Number plate validation service."""

import re
from typing import List, Set
from ..models import PlateNumber
from ..settings import get_config


class PlateValidationService:
    """Service for validating number plates."""
    
    def __init__(self):
        self.config = get_config()
    
    def is_valid_number_format(self, number: int) -> bool:
        """Check if a number meets the basic format requirements."""
        config = self.config.validation
        digits = len(str(number))
        
        # Check digit count
        if not (config.min_digits <= digits <= config.max_digits):
            return False
        
        # Check if ends with zero (usually not allowed)
        if not config.allow_zero_ending and number % 10 == 0:
            return False
        
        return True
    
    def sanitize_input_string(self, input_string: str) -> str:
        """Sanitize user input string."""
        if not isinstance(input_string, str):
            return ""
        
        # Remove potentially dangerous characters
        sanitized = re.sub(r'[^\d,\s-]', '', input_string)
        
        # Limit length to prevent DoS
        max_length = self.config.validation.max_custom_numbers * 10  # Reasonable limit
        return sanitized[:max_length]
    
    def parse_custom_numbers(self, input_string: str) -> List[PlateNumber]:
        """Parse comma-separated numbers from user input."""
        if not input_string or not input_string.strip():
            return []
        
        # Sanitize input
        sanitized = self.sanitize_input_string(input_string)
        
        numbers = []
        seen_numbers: Set[int] = set()
        
        # Split by comma and process each number
        for num_str in sanitized.split(','):
            num_str = num_str.strip()
            
            # Handle ranges (e.g., "12345-12350")
            if '-' in num_str:
                try:
                    start_str, end_str = num_str.split('-', 1)
                    start = int(start_str.strip())
                    end = int(end_str.strip())
                    
                    # Limit range size to prevent DoS
                    if end - start > 100:
                        continue
                    
                    for num in range(start, end + 1):
                        if self._add_number_if_valid(num, numbers, seen_numbers):
                            # Stop if we hit the limit
                            if len(numbers) >= self.config.validation.max_custom_numbers:
                                break
                    
                except ValueError:
                    continue  # Skip invalid ranges
            else:
                # Single number
                try:
                    num = int(num_str)
                    self._add_number_if_valid(num, numbers, seen_numbers)
                except ValueError:
                    continue  # Skip invalid numbers
            
            # Stop if we hit the limit
            if len(numbers) >= self.config.validation.max_custom_numbers:
                break
        
        return numbers
    
    def _add_number_if_valid(self, num: int, numbers: List[PlateNumber], seen_numbers: Set[int]) -> bool:
        """Add a number to the list if it's valid and not a duplicate."""
        # Check for duplicates
        if num in seen_numbers:
            return False
        
        # Check if number is valid
        if not self.is_valid_number_format(num):
            return False
        
        # Add to collections
        seen_numbers.add(num)
        plate = PlateNumber(
            number=num,
            digits=len(str(num)),
            digit_sum=sum(int(d) for d in str(num))
        )
        numbers.append(plate)
        return True
    
    def validate_number_list(self, numbers: List[int]) -> List[PlateNumber]:
        """Validate a list of numbers and return valid PlateNumber objects."""
        valid_plates = []
        seen_numbers: Set[int] = set()
        
        for num in numbers:
            if self._add_number_if_valid(num, valid_plates, seen_numbers):
                if len(valid_plates) >= self.config.validation.max_custom_numbers:
                    break
        
        return valid_plates