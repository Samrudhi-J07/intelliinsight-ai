import time
import random
from typing import Callable
from functools import wraps
import asyncio

class RateLimitHandler:
    """Handles rate limits with exponential backoff for sync and async functions"""
    
    def __init__(self, max_retries=5, base_delay=1, max_delay=60):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
    
    def handle_429(self, func: Callable) -> Callable:
        """Decorator to handle rate limit errors"""
        if asyncio.iscoroutinefunction(func):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                retries = 0
                while retries < self.max_retries:
                    try:
                        return await func(*args, **kwargs)
                    except Exception as e:
                        if '429' in str(e) or 'rate_limit' in str(e).lower() or 'too many requests' in str(e).lower():
                            retries += 1
                            delay = min(self.base_delay * (2 ** retries) + random.uniform(0, 1), self.max_delay)
                            print(f"⚠️ Rate limit hit. Retry {retries}/{self.max_retries} in {delay:.2f}s")
                            await asyncio.sleep(delay)
                        else:
                            raise e
                raise Exception(f"Rate limit error after {self.max_retries} retries")
            return async_wrapper
        else:
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                retries = 0
                while retries < self.max_retries:
                    try:
                        return func(*args, **kwargs)
                    except Exception as e:
                        if '429' in str(e) or 'rate_limit' in str(e).lower() or 'too many requests' in str(e).lower():
                            retries += 1
                            delay = min(self.base_delay * (2 ** retries) + random.uniform(0, 1), self.max_delay)
                            print(f"⚠️ Rate limit hit. Retry {retries}/{self.max_retries} in {delay:.2f}s")
                            time.sleep(delay)
                        else:
                            raise e
                raise Exception(f"Rate limit error after {self.max_retries} retries")
            return sync_wrapper

rate_limiter = RateLimitHandler()
