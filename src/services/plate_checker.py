"""Number plate checking service."""

import time
from typing import Optional
from datetime import datetime

from ..models import PlateNumber, PlateStatus, CheckResult
from ..adapters import PlateCheckAdapter
from ..settings import get_config


class PlateCheckingService:
    """Service for checking plate availability."""
    
    def __init__(self, adapter: Optional[PlateCheckAdapter] = None):
        self.config = get_config()
        self.adapter = adapter or PlateCheckAdapter()
    
    async def check_plate_availability(self, plate: PlateNumber) -> CheckResult:
        """Check if a plate number is available."""
        start_time = time.time()
        
        try:
            # Use the adapter to check availability
            result = await self.adapter.check_availability(plate.number)
            
            # Calculate response time
            response_time_ms = int((time.time() - start_time) * 1000)
            
            # Update plate object
            plate.status = result.status
            plate.url = result.url
            plate.price = result.price  # Update price information
            plate.error_message = result.error_message
            plate.checked_at = datetime.now()
            
            return CheckResult(
                status=result.status,
                url=result.url,
                price=result.price,
                error_message=result.error_message,
                response_time_ms=response_time_ms
            )
            
        except Exception as e:
            # Handle unexpected errors
            response_time_ms = int((time.time() - start_time) * 1000)
            error_msg = f"Unexpected error: {str(e)}"
            
            plate.status = PlateStatus.ERROR
            plate.error_message = error_msg
            plate.checked_at = datetime.now()
            
            return CheckResult(
                status=PlateStatus.ERROR,
                url="",
                price=None,
                error_message=error_msg,
                response_time_ms=response_time_ms
            )
    
    def check_plate_availability_sync(self, plate: PlateNumber) -> CheckResult:
        """Synchronous wrapper for plate checking."""
        import asyncio
        
        try:
            # Try to get existing event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If loop is running, we need to use a different approach
                # This is common in Streamlit environments
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(self._sync_check_plate, plate)
                    return future.result(timeout=self.config.api.timeout_seconds)
            else:
                # No running loop, we can use async directly
                return loop.run_until_complete(self.check_plate_availability(plate))
        except Exception:
            # Fallback to synchronous implementation
            return self._sync_check_plate(plate)
    
    def _sync_check_plate(self, plate: PlateNumber) -> CheckResult:
        """Synchronous implementation of plate checking."""
        start_time = time.time()
        
        try:
            # Use synchronous adapter method
            result = self.adapter.check_availability_sync(plate.number)
            
            response_time_ms = int((time.time() - start_time) * 1000)
            
            plate.status = result.status
            plate.url = result.url
            plate.price = result.price  # Update price information
            plate.error_message = result.error_message
            plate.checked_at = datetime.now()
            
            return CheckResult(
                status=result.status,
                url=result.url,
                price=result.price,
                error_message=result.error_message,
                response_time_ms=response_time_ms
            )
            
        except Exception as e:
            response_time_ms = int((time.time() - start_time) * 1000)
            error_msg = f"Unexpected error: {str(e)}"
            
            plate.status = PlateStatus.ERROR
            plate.error_message = error_msg
            plate.checked_at = datetime.now()
            
            return CheckResult(
                status=PlateStatus.ERROR,
                url="",
                price=None,
                error_message=error_msg,
                response_time_ms=response_time_ms
            )