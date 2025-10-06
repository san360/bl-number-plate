"""Data models for the number plate checker application."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import List, Optional
import pandas as pd


class PlateStatus(Enum):
    """Enumeration of possible plate statuses."""
    PENDING = "Pending"
    AVAILABLE = "Available"
    UNAVAILABLE = "Unavailable"
    ERROR = "Error"


@dataclass
class PlateNumber:
    """Represents a number plate with its metadata."""
    number: int
    digits: int
    digit_sum: int
    status: PlateStatus = PlateStatus.PENDING
    url: str = ""
    price: Optional[str] = None  # Price information if available (e.g., "160 CHF")
    error_message: Optional[str] = None
    checked_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Calculate derived fields."""
        if self.digits == 0:
            self.digits = len(str(self.number))
        if self.digit_sum == 0:
            self.digit_sum = sum(int(d) for d in str(self.number))
    
    @property
    def is_valid_format(self) -> bool:
        """Check if number meets format requirements."""
        return (
            5 <= self.digits <= 6 and
            not self.ends_with_zero
        )
    
    @property
    def ends_with_zero(self) -> bool:
        """Check if number ends with zero."""
        return self.number % 10 == 0
    
    def to_dict(self) -> dict:
        """Convert to dictionary for DataFrame."""
        return {
            "Number": str(self.number),  # String to avoid .0 suffix
            "Digits": self.digits,
            "Sum": self.digit_sum,
            "Status": self.status.value,
            "Price": self.price or "",  # Include price in export
            "URL": self.url,
        }


@dataclass
class CheckingSession:
    """Represents a plate checking session state."""
    plates: List[PlateNumber]
    current_index: int = 0
    is_checking: bool = False
    
    @property
    def total_plates(self) -> int:
        """Total number of plates."""
        return len(self.plates)
    
    @property
    def checked_count(self) -> int:
        """Number of checked plates."""
        return sum(1 for plate in self.plates if plate.status != PlateStatus.PENDING)
    
    @property
    def available_count(self) -> int:
        """Number of available plates."""
        return sum(1 for plate in self.plates if plate.status == PlateStatus.AVAILABLE)
    
    @property
    def unavailable_count(self) -> int:
        """Number of unavailable plates."""
        return sum(1 for plate in self.plates if plate.status == PlateStatus.UNAVAILABLE)
    
    @property
    def error_count(self) -> int:
        """Number of plates with errors."""
        return sum(1 for plate in self.plates if plate.status == PlateStatus.ERROR)
    
    @property
    def progress(self) -> float:
        """Progress as a percentage (0.0 to 1.0)."""
        if self.total_plates == 0:
            return 0.0
        return self.current_index / self.total_plates
    
    @property
    def is_complete(self) -> bool:
        """Check if all plates have been processed."""
        return self.current_index >= self.total_plates
    
    @property
    def current_plate(self) -> Optional[PlateNumber]:
        """Get the current plate being processed."""
        if 0 <= self.current_index < self.total_plates:
            return self.plates[self.current_index]
        return None
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert plates to pandas DataFrame."""
        if not self.plates:
            return pd.DataFrame(columns=["Number", "Digits", "Sum", "Status", "URL"])
        
        return pd.DataFrame([plate.to_dict() for plate in self.plates])
    
    def get_available_plates(self) -> pd.DataFrame:
        """Get DataFrame of only available plates."""
        available_plates = [
            plate for plate in self.plates 
            if plate.status == PlateStatus.AVAILABLE
        ]
        
        if not available_plates:
            return pd.DataFrame(columns=["Number", "Digits", "Sum", "Status", "URL"])
        
        return pd.DataFrame([plate.to_dict() for plate in available_plates])
    
    def add_plates(self, plates: List[PlateNumber], clear_existing: bool = False) -> int:
        """Add plates to the session, optionally clearing existing ones."""
        if clear_existing:
            self.plates.clear()
            self.current_index = 0
            self.is_checking = False
        
        # Remove duplicates within new plates and against existing plates
        existing_numbers = {plate.number for plate in self.plates}
        unique_plates = []
        
        for plate in plates:
            if plate.number not in existing_numbers:
                unique_plates.append(plate)
                existing_numbers.add(plate.number)
        
        self.plates.extend(unique_plates)
        return len(unique_plates)
    
    def reset(self):
        """Reset the session to initial state."""
        self.plates.clear()
        self.current_index = 0
        self.is_checking = False


@dataclass
class CheckResult:
    """Result of a plate availability check."""
    status: PlateStatus
    url: str
    price: Optional[str] = None  # Extracted price if available
    error_message: Optional[str] = None
    response_time_ms: Optional[int] = None