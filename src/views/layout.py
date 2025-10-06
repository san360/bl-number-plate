"""Main application layout and styling."""

import streamlit as st
from ..settings import get_config


def apply_custom_css():
    """Apply custom CSS styling to the application."""
    st.markdown("""
    <style>
        .main {
            padding: 0rem 1rem;
        }
        .stButton>button {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 0.75rem;
            font-weight: 600;
            border-radius: 8px;
        }
        .stButton>button:hover {
            background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        }
        div[data-testid="stMetricValue"] {
            font-size: 28px;
            font-weight: 700;
        }
        .available-badge {
            background-color: #d4edda;
            color: #155724;
            padding: 4px 12px;
            border-radius: 12px;
            font-weight: 600;
            font-size: 11px;
        }
        .unavailable-badge {
            background-color: #f8d7da;
            color: #721c24;
            padding: 4px 12px;
            border-radius: 12px;
            font-weight: 600;
            font-size: 11px;
        }
        .error-badge {
            background-color: #fff3cd;
            color: #856404;
            padding: 4px 12px;
            border-radius: 12px;
            font-weight: 600;
            font-size: 11px;
        }
        .security-notice {
            background-color: #e8f4fd;
            border: 1px solid #bee5eb;
            border-radius: 4px;
            padding: 0.75rem;
            margin: 0.5rem 0;
            font-size: 0.85rem;
            color: #0c5460;
        }
    </style>
    """, unsafe_allow_html=True)


def configure_page():
    """Configure Streamlit page settings."""
    config = get_config()
    
    st.set_page_config(
        page_title=config.ui.page_title,
        page_icon=config.ui.page_icon,
        layout=config.ui.layout,
        initial_sidebar_state="expanded"
    )


def render_header():
    """Render the application header."""
    config = get_config()
    
    st.title(f"{config.ui.page_icon} {config.ui.page_title}")
    st.markdown("**Check Swiss number plates only**")
    
    # Add security notice if in debug mode
    if config.debug_mode:
        st.markdown("""
        <div class="security-notice">
            🔒 <strong>Security Notice:</strong> This application validates and sanitizes all inputs. 
            Rate limiting is enforced to prevent abuse.
        </div>
        """, unsafe_allow_html=True)


def render_footer():
    """Render the application footer."""
    config = get_config()
    
    st.divider()
    st.markdown(f"""
    <div style='text-align: center; color: #666; font-size: 12px;'>
        <p>{config.ui.page_icon} Swiss Number Plate Checker v{config.app_version}</p>
        <p>Built with Streamlit ❤️ | Fast checking with instant results</p>
    </div>
    """, unsafe_allow_html=True)