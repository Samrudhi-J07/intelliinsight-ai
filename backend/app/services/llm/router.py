from typing import Dict, Any, List
from app.services.llm.providers import LLM_PROVIDERS

class LLMRouter:
    """Smart router that selects best LLM provider based on usage threshold"""
    
    def __init__(self):
        self.providers_config = LLM_PROVIDERS
        self.usage = {provider: 0 for provider in self.providers_config}
        
    def get_best_provider(self, token_counter=None, task_type: str = 'chat') -> str:
        """Get the best available provider based on daily usage"""
        if token_counter:
            # Sync usage from the token counter
            for p in self.usage:
                if p in token_counter.total_used:
                    self.usage[p] = token_counter.total_used[p]

        available = []
        for provider, usage in self.usage.items():
            limit = self.providers_config[provider]["rate_limit"]
            if limit is None or usage < limit * 0.8:  # 80% threshold
                available.append({
                    'name': provider,
                    'usage_percentage': (usage / limit * 100) if limit else 0
                })
        
        if not available:
            return 'ollama'  # Fallback to local
        
        # Sort by usage percentage (lowest first)
        available.sort(key=lambda x: x['usage_percentage'])
        return available[0]['name']

# Global singleton
llm_router = LLMRouter()
