class LLMFallback:
    """Multi-level fallback strategy"""
    
    def __init__(self):
        self.fallback_chain = [
            {'provider': 'groq'},
            {'provider': 'openai'},
            {'provider': 'ollama'}
        ]
        self.current_index = 0
    
    def get_next_provider(self) -> dict:
        """Get next provider in fallback chain"""
        if self.current_index < len(self.fallback_chain):
            provider = self.fallback_chain[self.current_index]
            self.current_index += 1
            return provider
        return None
    
    def reset(self):
        """Reset fallback chain"""
        self.current_index = 0
