"""Data tables and export functionality."""

import streamlit as st
import pandas as pd
from datetime import datetime
from io import StringIO

from ..utils import get_state_manager, InputValidator, SecurityError


class DataTablesView:
    """Component for displaying data tables and export functionality."""
    
    def __init__(self):
        self.state_manager = get_state_manager()
    
    def render(self):
        """Render data tables with tabs."""
        session = self.state_manager.checking_session
        
        # Create tabs
        tab1, tab2 = st.tabs([
            "📊 All Results", 
            "✅ Available Only"
        ])
        
        with tab1:
            self._render_all_results_tab(session)
        
        with tab2:
            self._render_available_only_tab(session)
    
    def _render_all_results_tab(self, session):
        """Render the all results tab."""
        st.subheader("All Results")
        
        if session.total_plates > 0:
            df = session.to_dataframe()
            self._render_dataframe(df)
        else:
            st.info("👆 Add custom numbers in the sidebar to get started!")
    
    def _render_available_only_tab(self, session):
        """Render the available plates only tab."""
        st.subheader("Available Plates Only")
        
        available_df = session.get_available_plates()
        
        if not available_df.empty:
            self._render_dataframe(available_df)
            self._render_export_options(available_df, session.to_dataframe())
        else:
            st.info("No available plates found yet. Keep checking!")
    
    def _render_dataframe(self, df: pd.DataFrame):
        """Render a dataframe with proper configuration."""
        if df.empty:
            return
        
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "URL": st.column_config.LinkColumn(
                    "Link",
                    display_text="View"
                ),
                "Number": st.column_config.TextColumn(
                    "Number",
                    help="Plate number"
                ),
                "Status": st.column_config.TextColumn(
                    "Status",
                    help="Availability status"
                ),
                "Price": st.column_config.TextColumn(
                    "Price",
                    help="Auction price (if available)"
                )
            }
        )
    
    def _render_export_options(self, available_df: pd.DataFrame, all_df: pd.DataFrame):
        """Render export options for CSV download."""
        col1, col2 = st.columns(2)
        
        with col1:
            # Download available plates
            if not available_df.empty:
                csv_available = self._dataframe_to_csv(available_df)
                filename_available = self._generate_filename("available_plates")
                
                st.download_button(
                    label="📥 Download Available Plates (CSV)",
                    data=csv_available,
                    file_name=filename_available,
                    mime="text/csv",
                    help="Download only the available plates"
                )
        
        with col2:
            # Download all results
            if not all_df.empty:
                csv_all = self._dataframe_to_csv(all_df)
                filename_all = self._generate_filename("all_results")
                
                st.download_button(
                    label="📥 Download All Results (CSV)",
                    data=csv_all,
                    file_name=filename_all,
                    mime="text/csv",
                    help="Download all plate checking results"
                )
    
    def _dataframe_to_csv(self, df: pd.DataFrame) -> str:
        """Convert dataframe to CSV string safely."""
        try:
            return df.to_csv(index=False)
        except Exception as e:
            st.error(f"Error generating CSV: {e}")
            return ""
    
    def _generate_filename(self, prefix: str) -> str:
        """Generate a safe filename for downloads."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{prefix}_{timestamp}.csv"
            
            # Validate filename for security
            return InputValidator.validate_filename(filename)
            
        except SecurityError as e:
            st.error(f"Filename security error: {e}")
            return "export.csv"  # Fallback