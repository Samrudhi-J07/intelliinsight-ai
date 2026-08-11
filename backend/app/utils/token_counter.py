import tiktoken
import time
from typing import Dict, Any

class TokenCounter:
    """Track token usage across providers"""
    
    def __init__(self):
        self.usage_log = []
        self.total_used = {
            'groq': 0,
            'openai': 0,
            'ollama': 0,
            'huggingface': 0
        }
        self.daily_limit = 100000
    
    def count_tokens(self, text: str, model: str = "gpt-3.5-turbo") -> int:
        """Count tokens in text"""
        try:
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        except:
            # Fallback: estimate tokens (approx 4 chars per token)
            return len(text) // 4
    
    def log_usage(self, provider: str, prompt: str, response: str) -> int:
        """Log token usage for a request"""
        prompt_tokens = self.count_tokens(prompt)
        response_tokens = self.count_tokens(response)
        total = prompt_tokens + response_tokens
        
        self.usage_log.append({
            'provider': provider,
            'prompt_tokens': prompt_tokens,
            'response_tokens': response_tokens,
            'total_tokens': total,
            'timestamp': time.time()
        })
        
        if provider in self.total_used:
            self.total_used[provider] += total
        
        # Check if approaching limit
        if provider in self.total_used and self.total_used[provider] > self.daily_limit * 0.8:
            print(f"⚠️ Provider {provider} at {self.total_used[provider]/self.daily_limit*100:.1f}% of daily limit")
        
        # Keep log size manageable
        if len(self.usage_log) > 1000:
            self.usage_log = self.usage_log[-1000:]
            
        return total
    
    def get_usage_report(self) -> dict:
        """Get usage report"""
        total_used_sum = sum(self.total_used.values())
        return {
            'total_used': self.total_used,
            'daily_limit': self.daily_limit,
            'remaining': max(0, self.daily_limit - total_used_sum),
            'percentage_used': (total_used_sum / self.daily_limit * 100) if self.daily_limit > 0 else 0,
            'by_provider': self.total_used,
            'recent_activity': self.usage_log[-10:]
        }

# Global singleton
token_counter = TokenCounter()
