import logging
from typing import Dict, List, Any
import datetime

logger = logging.getLogger(__name__)

class MemoryManager:
    """
    Handles storage, retrieval, and persistence of conversation history.
    """
    def __init__(self):
        # In-memory storage for now. Can be backed by SQLAlchemy later.
        self.history: List[Dict[str, Any]] = []
        
    def add_interaction(self, user_query: str, ai_response: str, context: Dict[str, Any] = None):
        """Store a single turn of conversation."""
        entry = {
            'timestamp': datetime.datetime.now().isoformat(),
            'user': user_query,
            'ai': ai_response,
            'context': context or {}
        }
        self.history.append(entry)
        
    def get_history(self) -> List[Dict[str, Any]]:
        """Retrieve the entire conversation history."""
        return self.history
        
    def get_recent_history(self, turns: int = 5) -> List[Dict[str, Any]]:
        """Retrieve the most recent conversation turns."""
        return self.history[-turns:]
        
    def clear_history(self):
        """Clear the current session's memory."""
        self.history = []
        
    def search_history(self, keyword: str) -> List[Dict[str, Any]]:
        """Search past queries for a keyword."""
        keyword = keyword.lower()
        return [
            entry for entry in self.history
            if keyword in entry['user'].lower() or keyword in entry['ai'].lower()
        ]
        
    def export_logs(self) -> str:
        """Export history as a readable string."""
        log = []
        for entry in self.history:
            log.append(f"[{entry['timestamp']}] User: {entry['user']}")
            log.append(f"[{entry['timestamp']}] AI: {entry['ai']}\n")
        return "\n".join(log)
