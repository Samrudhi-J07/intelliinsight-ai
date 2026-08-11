import hashlib
from datetime import datetime, timedelta
from typing import Optional

class ResponseCache:
    """Cache LLM responses to reduce API calls"""
    
    def __init__(self):
        self.cache = {}
        self.ttl = timedelta(hours=24)  # 24 hours
    
    def _get_key(self, prompt: str, model: str) -> str:
        """Generate cache key"""
        content = f"{prompt}:{model}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def get(self, prompt: str, model: str) -> Optional[str]:
        """Get cached response"""
        key = self._get_key(prompt, model)
        if key in self.cache:
            entry = self.cache[key]
            if datetime.now() - entry['timestamp'] < self.ttl:
                return entry['response']
        return None
    
    def set(self, prompt: str, model: str, response: str):
        """Cache response"""
        key = self._get_key(prompt, model)
        self.cache[key] = {
            'response': response,
            'timestamp': datetime.now()
        }
    
    def clear(self):
        """Clear expired cache"""
        now = datetime.now()
        to_delete = [
            key for key, entry in self.cache.items()
            if now - entry['timestamp'] > self.ttl
        ]
        for key in to_delete:
            del self.cache[key]

# Global singleton
response_cache = ResponseCache()
