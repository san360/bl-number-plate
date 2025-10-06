"""HTTP adapter for checking plate availability."""

import requests
import streamlit as st
from typing import Optional
from urllib.parse import urljoin, urlencode
import time
import logging

from ..models import PlateStatus, CheckResult
from ..settings import get_config


class PlateCheckAdapter:
    """Adapter for checking plate availability via HTTP API."""
    
    def __init__(self):
        self.config = get_config()
        self.logger = logging.getLogger(__name__)
        self._last_request_time = 0
        self._request_count = 0
        self._minute_start = time.time()
    
    def _enforce_rate_limit(self):
        """Enforce rate limiting."""
        current_time = time.time()
        
        # Reset counter every minute
        if current_time - self._minute_start > 60:
            self._request_count = 0
            self._minute_start = current_time
        
        # Check if we've exceeded the rate limit
        if self._request_count >= self.config.api.rate_limit_per_minute:
            sleep_time = 60 - (current_time - self._minute_start)
            if sleep_time > 0:
                time.sleep(sleep_time)
                self._request_count = 0
                self._minute_start = time.time()
        
        self._request_count += 1
        self._last_request_time = current_time
    
    def _build_url(self, plate_number: int) -> str:
        """Build the API URL for checking a plate number."""
        params = {
            'tabNumber': '4',
            'categorieID': '1',
            'recherche': '1',
            'x': '0',
            'y': '0',
            'noPlaque.value': str(plate_number),
            'rangeMin.value': '',
            'rangeMax.value': '',
            'priceMin.value': '',
            'priceMax.value': ''
        }
        
        query_string = urlencode(params)
        return f"{self.config.api.base_url}/ecari-auction/ui/app/init?{query_string}"
    
    @st.cache_data(ttl=300, show_spinner=False)  # Cache for 5 minutes
    def _cached_request(_self, url: str) -> tuple[int, str]:
        """Make cached HTTP request."""
        return _self._make_request(url)
    
    def _make_request(self, url: str) -> tuple[int, str]:
        """Make HTTP request with retry logic."""
        self._enforce_rate_limit()
        
        for attempt in range(self.config.api.max_retries):
            try:
                response = requests.get(
                    url,
                    timeout=self.config.api.timeout_seconds,
                    headers={
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                        'Accept-Language': 'en-US,en;q=0.5',
                        'Accept-Encoding': 'gzip, deflate',
                        'Connection': 'keep-alive',
                    }
                )
                
                return response.status_code, response.text.lower()
                
            except requests.exceptions.Timeout:
                self.logger.warning(f"Request timeout (attempt {attempt + 1}/{self.config.api.max_retries})")
                if attempt == self.config.api.max_retries - 1:
                    raise
                time.sleep(1)  # Brief delay before retry
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Request failed (attempt {attempt + 1}/{self.config.api.max_retries}): {e}")
                if attempt == self.config.api.max_retries - 1:
                    raise
                time.sleep(1)  # Brief delay before retry
    
    def _parse_response(self, status_code: int, response_text: str) -> PlateStatus:
        """Parse HTTP response to determine plate status based on actual Basel-Landschaft structure."""
        if status_code != 200:
            return PlateStatus.ERROR
        
        response_lower = response_text.lower()
        
        # Focus on the active tab content (tabContent4 without display:none)
        # Extract the active tab content to avoid false positives from hidden sections
        import re
        
        # Find tabContent4 specifically (which is the active car tab)
        tab4_pattern = r'<div id="tabcontent4"[^>]*>(.*?)<div class="bikecontent"'
        tab4_match = re.search(tab4_pattern, response_text, re.IGNORECASE | re.DOTALL)
        
        if tab4_match:
            active_content = tab4_match.group(1).lower()
        else:
            # Fallback: look for any tabContent without display:none
            tab_pattern = r'<div id="tabcontent\d+"[^>]*>(?![^<]*display:\s*none)(.*?)(?:<div class="bikecontent"|</div>\s*</div>)'
            tab_match = re.search(tab_pattern, response_text, re.IGNORECASE | re.DOTALL)
            
            if tab_match:
                active_content = tab_match.group(1).lower()
            else:
                # Final fallback: use entire response but be more specific
                active_content = response_lower
        
        # Check for availability indicators first (in active content)
        # Available plates have: <div class="reservationPrice">number</div>
        availability_indicators = [
            'reservationprice',  # The price div indicates availability
            'class="reservationprice"',
            'reservationplate plaqueauto'  # Container class for available plates
        ]
        
        for indicator in availability_indicators:
            if indicator in active_content:
                return PlateStatus.AVAILABLE
        
        # Check for explicit unavailable indicators (only in active content)
        unavailable_indicators = [
            'kontrollschilder nicht verfügbar',
            'nicht verfügbar',
            'nicht verfuegbar',
            'keine ergebnisse',
            'no results'
        ]
        
        for indicator in unavailable_indicators:
            if indicator in active_content:
                return PlateStatus.UNAVAILABLE
        
        # If no clear indicators found, default to unavailable for safety
        return PlateStatus.UNAVAILABLE
    
    def _extract_price(self, response_text: str) -> Optional[str]:
        """Extract price information from Basel-Landschaft auction HTML."""
        import re
        
        # Look for the reservationPrice div: <div class="reservationPrice">160</div>
        reservation_price_pattern = r'<div\s+class="reservationPrice">\s*(\d+(?:\.\d{2})?)\s*</div>'
        match = re.search(reservation_price_pattern, response_text, re.IGNORECASE)
        
        if match:
            price_value = match.group(1)
            # Format as Swiss francs
            return f"{price_value} CHF"
        
        # Fallback: look for other price patterns in case structure changes
        fallback_patterns = [
            r'reservationPrice["\']?\s*>\s*(\d+(?:\.\d{2})?)\s*<',  # More flexible div pattern
            r'preis["\']?\s*>\s*(\d+(?:\.\d{2})?)\s*<',  # German price field
            r'(\d+(?:\.\d{2})?)\s*CHF',  # Direct CHF mentions
            r'CHF\s*(\d+(?:\.\d{2})?)',  # CHF prefix
        ]
        
        for pattern in fallback_patterns:
            match = re.search(pattern, response_text, re.IGNORECASE)
            if match:
                price_value = match.group(1)
                # Add CHF suffix if not already present
                if 'CHF' not in price_value.upper():
                    return f"{price_value} CHF"
                return price_value
        
        return None
    
    async def check_availability(self, plate_number: int) -> CheckResult:
        """Check plate availability asynchronously."""
        # For now, delegate to synchronous implementation
        return self.check_availability_sync(plate_number)
    
    def check_availability_sync(self, plate_number: int) -> CheckResult:
        """Check plate availability synchronously."""
        url = self._build_url(plate_number)
        
        try:
            # Use cached request if available
            status_code, response_text = self._cached_request(url)
            status = self._parse_response(status_code, response_text)
            
            # Extract price if plate is available
            price = None
            if status == PlateStatus.AVAILABLE:
                price = self._extract_price(response_text)
            
            return CheckResult(
                status=status,
                url=url,
                price=price,
                error_message=None if status != PlateStatus.ERROR else f"HTTP {status_code}"
            )
            
        except requests.exceptions.Timeout:
            return CheckResult(
                status=PlateStatus.ERROR,
                url=url,
                price=None,
                error_message="Request timeout"
            )
            
        except requests.exceptions.RequestException as e:
            return CheckResult(
                status=PlateStatus.ERROR,
                url=url,
                price=None,
                error_message=f"Network error: {str(e)}"
            )
            
        except Exception as e:
            self.logger.error(f"Unexpected error checking plate {plate_number}: {e}")
            return CheckResult(
                status=PlateStatus.ERROR,
                url=url,
                price=None,
                error_message=f"Unexpected error: {str(e)}"
            )