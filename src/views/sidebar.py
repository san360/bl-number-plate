"""Sidebar controls and inputs."""

import streamlit as st
from typing import Optional, Tuple

from ..services import PlateValidationService
from ..utils import InputValidator, SecurityError, get_state_manager
from ..models import PlateNumber


class SidebarView:
    """Sidebar component for controls and inputs."""
    
    def __init__(self):
        self.validation_service = PlateValidationService()
        self.state_manager = get_state_manager()
    
    def render(self) -> Optional[Tuple[str, bool]]:
        """Render sidebar and return user actions."""
        with st.sidebar:
            st.header("📋 Controls")
            
            # Add custom numbers section
            action = self._render_custom_numbers_section()
            
            st.divider()
            
            # Checking controls section
            self._render_checking_controls()
            
            st.divider()
            
            # Info section
            self._render_info_section()
            
            return action
    
    def _render_custom_numbers_section(self) -> Optional[Tuple[str, bool]]:
        """Render the custom numbers input section."""
        st.subheader("➕ Add Custom Numbers")
        
        # Custom number input
        custom_input = st.text_area(
            "Enter numbers (comma-separated)",
            placeholder="12345, 54321, 67890",
            help="Numbers must be 5-6 digits and not end with 0. Duplicates will be automatically removed.",
            max_chars=10000  # Reasonable limit
        )
        
        # Clear existing checkbox
        clear_existing = st.checkbox(
            "🗑 Clear existing numbers first", 
            help="Remove all existing numbers before adding custom ones"
        )
        
        # Add button
        if st.button("Add Custom Numbers"):
            if custom_input.strip():
                try:
                    # Validate input
                    if not InputValidator.validate_number_input(custom_input):
                        st.error("⚠️ Invalid input format. Only numbers, commas, spaces, and hyphens allowed.")
                        return None
                    
                    # Parse numbers
                    plates = self.validation_service.parse_custom_numbers(custom_input)
                    
                    if plates:
                        # Add to state
                        added_count = self.state_manager.add_plates(plates, clear_existing)
                        
                        if clear_existing:
                            st.success(f"✅ Replaced all numbers with {added_count} custom numbers!")
                        else:
                            st.success(f"✅ Added {added_count} numbers!")
                        
                        return ("add_numbers", clear_existing)
                    else:
                        st.warning("⚠️ No valid numbers found")
                        
                except SecurityError as e:
                    st.error(f"🔒 Security Error: {e}")
                except Exception as e:
                    st.error(f"❌ Error: {e}")
                    self.state_manager.set_error(str(e))
            else:
                st.warning("⚠️ Please enter at least one number")
        
        return None
    
    def _render_checking_controls(self):
        """Render checking control buttons."""
        st.subheader("🎮 Checking Controls")
        
        session = self.state_manager.checking_session
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("▶️ Start/Resume", disabled=session.is_checking):
                self.state_manager.start_checking()
                st.rerun()
        
        with col2:
            if st.button("⏸️ Pause", disabled=not session.is_checking):
                self.state_manager.pause_checking()
                st.rerun()
        
        if st.button("🔄 Reset All"):
            self.state_manager.reset()
            st.rerun()
    
    def _render_info_section(self):
        """Render the information section."""
        st.subheader("ℹ️ About")
        
        # Show rate limiting info
        config = self.validation_service.config
        
        st.info(f"""
        **How it works:**
    - Add your own custom numbers (supports single values & small ranges)
    - Checks availability (max {config.api.rate_limit_per_minute}/min enforced)
    - Caches recent responses for speed (5 min)
    - Export results to CSV (no Excel export)
    - Works on any device (responsive Streamlit UI)
        
        **Security Features:**
        - Input validation and sanitization
        - Rate limiting protection
    - No permanent data storage (session only)
        """)
        
        # Show debug info if enabled
        if config.debug_mode:
            with st.expander("🔧 Debug Info"):
                debug_info = self.state_manager.get_debug_info()
                if debug_info:
                    st.json(debug_info)
                else:
                    st.text("No debug information available")