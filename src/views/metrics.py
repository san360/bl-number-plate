"""Metrics and progress display components."""

import streamlit as st
from ..utils import get_state_manager


class MetricsView:
    """Component for displaying metrics and progress."""
    
    def __init__(self):
        self.state_manager = get_state_manager()
    
    def render(self):
        """Render metrics and progress indicators."""
        session = self.state_manager.checking_session
        
        # Main metrics row
        self._render_metrics_row(session)
        
        # Progress bar
        self._render_progress_bar(session)
        
        # Status message
        self._render_status_message(session)
    
    def _render_metrics_row(self, session):
        """Render the main metrics in columns."""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Numbers", session.total_plates)
        
        with col2:
            st.metric("Checked", session.checked_count)
        
        with col3:
            available_count = session.available_count
            delta = f"+{available_count}" if available_count > 0 else None
            st.metric("Available", available_count, delta=delta)
        
        with col4:
            st.metric("Unavailable", session.unavailable_count)
    
    def _render_progress_bar(self, session):
        """Render progress bar if checking has started."""
        if session.current_index > 0:
            progress_text = f"Progress: {session.current_index}/{session.total_plates}"
            st.progress(session.progress, text=progress_text)
    
    def _render_status_message(self, session):
        """Render current status message."""
        if session.is_checking:
            if not session.is_complete:
                current_plate = session.current_plate
                if current_plate:
                    st.info(
                        f"🔍 Checking number: **{current_plate.number}** "
                        f"({session.current_index + 1}/{session.total_plates})"
                    )
                else:
                    st.info("🔍 Preparing to check...")
            else:
                st.success("✅ All numbers checked!")
                # Auto-pause when complete
                self.state_manager.pause_checking()
        else:
            if session.total_plates == 0:
                st.info("📝 Add some custom numbers in the sidebar to begin checking")
            elif session.current_index == 0:
                st.info("👆 Click **Start/Resume** in the sidebar to begin checking")
            else:
                st.warning("⏸️ Checking paused. Click **Start/Resume** to continue")
        
        # Show error if present
        error = self.state_manager.get_error()
        if error:
            st.error(f"❌ Error: {error}")
            # Clear error after showing
            self.state_manager.clear_error()