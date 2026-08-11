import time
from typing import Optional
from app.services.llm.router import llm_router
from app.services.llm.fallback import LLMFallback
from app.services.llm.providers import get_llm
from app.utils.rate_limit_handler import rate_limiter
from app.utils.token_counter import token_counter
from app.utils.cache import response_cache

class LLMExecutor:
    """Centralized LLM execution with fallback, tracking, rate-limiting, and caching."""
    def __init__(self):
        self.fallback = LLMFallback()

    @rate_limiter.handle_429
    def invoke(self, prompt: str, cache_domain: str = "general", **kwargs) -> str:
        """Execute prompt with intelligent fallback"""
        
        # Check cache
        cached = response_cache.get(prompt, cache_domain)
        if cached:
            return cached
            
        error = None
        self.fallback.reset()
        
        for attempt in range(4):
            try:
                # Get best provider
                if attempt == 0:
                    provider_name = llm_router.get_best_provider(token_counter)
                else:
                    next_provider = self.fallback.get_next_provider()
                    if not next_provider:
                        break
                    provider_name = next_provider['provider']
                    print(f"[SWITCH] Switching to {provider_name} for fallback")

                # Instantiate provider
                llm = get_llm(provider_name, **kwargs)
                
                # Execute
                response = llm.invoke(prompt)
                response_text = response.content.strip()
                
                # Track usage
                token_counter.log_usage(provider_name, prompt, response_text)
                
                # Cache response
                response_cache.set(prompt, cache_domain, response_text)
                
                return response_text
                
            except Exception as e:
                error = str(e)
                print(f"[ERROR] Attempt {attempt+1} failed: {error}")
                time.sleep(2 ** attempt)
        
        raise Exception(f"All LLM providers failed. Last error: {error}")

llm_executor = LLMExecutor()
