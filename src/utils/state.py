"""Session state management utilities."""

import streamlit as st
from typing import Any, Optional, TypeVar, Generic, Callable
from dataclasses import dataclass, field

from ..models import CheckingSession, PlateNumber

T = TypeVar('T')


class SessionStateManager(Generic[T]):
    """Generic session state manager for type-safe state access."""
    
    def __init__(self, key: str, default_factory: Callable[[], T]):
        self.key = key
        self.default_factory = default_factory
    
    def get(self) -> T:
        """Get value from session state, creating with default if not exists."""
        if self.key not in st.session_state:
            st.session_state[self.key] = self.default_factory()
        return st.session_state[self.key]
    
    def set(self, value: T) -> None:
        """Set value in session state."""
        st.session_state[self.key] = value
    
    def clear(self) -> None:
        """Remove value from session state."""
        if self.key in st.session_state:
            del st.session_state[self.key]
    
    def exists(self) -> bool:
        """Check if value exists in session state."""
        return self.key in st.session_state


@dataclass
class AppState:
    """Application state container."""
    checking_session: CheckingSession = field(default_factory=lambda: CheckingSession([]))
    last_error: Optional[str] = None
    debug_info: dict = field(default_factory=dict)


class AppStateManager:
    """Centralized application state management."""
    
    def __init__(self):
        self._session_manager = SessionStateManager(
            "app_state", 
            lambda: AppState()
        )
    
    @property
    def state(self) -> AppState:
        """Get current application state."""
        return self._session_manager.get()
    
    @property
    def checking_session(self) -> CheckingSession:
        """Get current checking session."""
        return self.state.checking_session
    
    def update_session(self, session: CheckingSession) -> None:
        """Update checking session."""
        state = self.state
        state.checking_session = session
        self._session_manager.set(state)
    
    def set_error(self, error: str) -> None:
        """Set last error message."""
        state = self.state
        state.last_error = error
        self._session_manager.set(state)
    
    def clear_error(self) -> None:
        """Clear last error message."""
        state = self.state
        state.last_error = None
        self._session_manager.set(state)
    
    def get_error(self) -> Optional[str]:
        """Get last error message."""
        return self.state.last_error
    
    def add_debug_info(self, key: str, value: Any) -> None:
        """Add debug information."""
        state = self.state
        state.debug_info[key] = value
        self._session_manager.set(state)
    
    def get_debug_info(self) -> dict:
        """Get all debug information."""
        return self.state.debug_info.copy()
    
    def reset(self) -> None:
        """Reset all application state."""
        self._session_manager.set(AppState())
    
    def start_checking(self) -> None:
        """Start the checking process."""
        session = self.checking_session
        session.is_checking = True
        self.update_session(session)
    
    def pause_checking(self) -> None:
        """Pause the checking process."""
        session = self.checking_session
        session.is_checking = False
        self.update_session(session)
    
    def add_plates(self, plates: list[PlateNumber], clear_existing: bool = False) -> int:
        """Add plates to the checking session."""
        session = self.checking_session
        added_count = session.add_plates(plates, clear_existing)
        self.update_session(session)
        return added_count
    
    def next_plate(self) -> None:
        """Move to the next plate in the checking process."""
        session = self.checking_session
        session.current_index += 1
        self.update_session(session)
    
    def update_current_plate(self, plate: PlateNumber) -> None:
        """Update the current plate being processed."""
        session = self.checking_session
        if 0 <= session.current_index < len(session.plates):
            session.plates[session.current_index] = plate
            self.update_session(session)


# Global state manager instance
_state_manager: Optional[AppStateManager] = None


def get_state_manager() -> AppStateManager:
    """Get the global state manager instance."""
    global _state_manager
    if _state_manager is None:
        _state_manager = AppStateManager()
    return _state_manager


def reset_state_manager() -> None:
    """Reset the global state manager (mainly for testing)."""
    global _state_manager
    _state_manager = None