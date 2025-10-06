"""Main application entry point."""

import streamlit as st
import asyncio
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import our modules
from src.views import (
    configure_page, apply_custom_css, render_header, render_footer,
    SidebarView, MetricsView, DataTablesView
)
from src.services import PlateCheckingService
from src.adapters import PlateCheckAdapter
from src.utils import get_state_manager
from src.settings import get_config


class NumberPlateApp:
    """Main application controller."""
    
    def __init__(self):
        self.config = get_config()
        self.state_manager = get_state_manager()
        self.checking_service = PlateCheckingService(PlateCheckAdapter())
        
        # Initialize views
        self.sidebar_view = SidebarView()
        self.metrics_view = MetricsView()
        self.tables_view = DataTablesView()
    
    def run(self):
        """Run the main application."""
        try:
            # Configure page and styling
            configure_page()
            apply_custom_css()
            
            # Render header
            render_header()
            
            # Render sidebar and get user actions
            sidebar_action = self.sidebar_view.render()
            
            # Handle background checking process
            self._handle_background_checking()
            
            # Render main content
            self.metrics_view.render()
            self.tables_view.render()
            
            # Render footer
            render_footer()
            
        except Exception as e:
            logger.error(f"Application error: {e}")
            st.error(f"Application error: {e}")
            if self.config.debug_mode:
                st.exception(e)
    
    def _handle_background_checking(self):
        """Handle the background checking process."""
        session = self.state_manager.checking_session
        
        if not session.is_checking:
            return
        
        if session.is_complete:
            # All plates checked, stop checking
            self.state_manager.pause_checking()
            return
        
        current_plate = session.current_plate
        if not current_plate:
            # No current plate, move to next or stop
            self.state_manager.next_plate()
            return
        
        # Check if current plate is already processed
        if current_plate.status.value != "Pending":
            # Already processed, move to next
            self.state_manager.next_plate()
            st.rerun()
            return
        
        # Process current plate
        try:
            # Add debug info
            self.state_manager.add_debug_info("checking_plate", current_plate.number)
            self.state_manager.add_debug_info("current_index", session.current_index)
            
            # Check plate availability
            result = self.checking_service.check_plate_availability_sync(current_plate)
            
            # Update the plate in the session
            self.state_manager.update_current_plate(current_plate)
            
            # Move to next plate
            self.state_manager.next_plate()
            
            # Add response time to debug info
            if result.response_time_ms:
                self.state_manager.add_debug_info("last_response_time_ms", result.response_time_ms)
            
            # Continue checking immediately
            st.rerun()
            
        except Exception as e:
            logger.error(f"Error checking plate {current_plate.number}: {e}")
            self.state_manager.set_error(f"Error checking plate {current_plate.number}: {e}")
            self.state_manager.pause_checking()


def main():
    """Main entry point."""
    try:
        app = NumberPlateApp()
        app.run()
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        st.error(f"Failed to start application: {e}")
        st.exception(e)


if __name__ == "__main__":
    main()