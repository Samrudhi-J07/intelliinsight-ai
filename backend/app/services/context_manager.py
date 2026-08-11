import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class ContextManager:
    """
    Tracks conversational context, extracted entities (regions, products),
    and filters to support natural multi-turn conversations.
    """
    def __init__(self):
        self.current_context: Dict[str, Any] = {
            'filters': {},
            'focus_entity': None,
            'time_period': None,
            'last_intent': None
        }
        
    def update_context(self, user_query: str, ai_response: str = ""):
        """
        Extracts entities from the query using basic heuristics (or NLP)
        and updates the rolling context.
        """
        query_lower = user_query.lower()
        
        # 1. Pronoun/Comparative resolution triggers
        if any(word in query_lower for word in ["it", "there", "that", "this"]):
            # Retain current focus_entity
            pass
            
        # 2. Extract specific regions (Mock logic, can be replaced by NER)
        regions = ['north', 'south', 'east', 'west']
        for region in regions:
            if region in query_lower:
                self.current_context['filters']['region'] = region.capitalize()
                self.current_context['focus_entity'] = region.capitalize()
                
        # 3. Extract time periods
        if "last month" in query_lower or "previous" in query_lower:
            self.current_context['time_period'] = 'last_month'
        elif "this year" in query_lower:
            self.current_context['time_period'] = 'this_year'
            
        # 4. Intent Tracking
        if "compare" in query_lower or "vs" in query_lower:
            self.current_context['last_intent'] = 'comparison'
        elif "trend" in query_lower:
            self.current_context['last_intent'] = 'trend'
            
    def get_context(self) -> Dict[str, Any]:
        """Return the active context dictionary."""
        return self.current_context
        
    def clear_context(self):
        """Reset the conversation context."""
        self.current_context = {
            'filters': {},
            'focus_entity': None,
            'time_period': None,
            'last_intent': None
        }

    def build_context_string(self) -> str:
        """Build a string representation of the context for the LLM prompt."""
        ctx_parts = []
        if self.current_context['filters']:
            filters_str = ", ".join(f"{k}={v}" for k,v in self.current_context['filters'].items())
            ctx_parts.append(f"Active Filters: {filters_str}")
            
        if self.current_context['time_period']:
            ctx_parts.append(f"Time Period Focus: {self.current_context['time_period']}")
            
        if self.current_context['focus_entity']:
            ctx_parts.append(f"Primary Focus Entity: {self.current_context['focus_entity']}")
            
        return " | ".join(ctx_parts) if ctx_parts else "No active context."
