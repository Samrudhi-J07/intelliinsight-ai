import os
import logging
import time
from typing import Dict, Any, List
import pandas as pd

try:
    from app.services.memory_manager import MemoryManager
    from app.services.context_manager import ContextManager
except ImportError:
    try:
        from backend.app.services.memory_manager import MemoryManager
        from backend.app.services.context_manager import ContextManager
    except ImportError:
        from memory_manager import MemoryManager
        from context_manager import ContextManager

from langchain_core.prompts import PromptTemplate
from app.services.llm.router import llm_router
from app.services.llm.fallback import LLMFallback
from app.services.llm.providers import get_llm
from app.utils.rate_limit_handler import rate_limiter
from app.utils.token_counter import token_counter
from app.utils.cache import response_cache

logger = logging.getLogger(__name__)

class ChatManager:
    """
    Production Chat Manager orchestrating Memory, Context, and Multi-Provider LLMs.
    """
    def __init__(self, df: pd.DataFrame, model_name: str = "llama-3.1-8b-instant"):
        self.df = df.copy()
        self.memory = MemoryManager()
        self.context = ContextManager()
        self.fallback = LLMFallback()
        self.default_model = model_name
        
        self.prompt_template = PromptTemplate(
            input_variables=["history", "context", "query", "columns"],
            template="""
            You are IntelliInsight AI, a highly advanced, professional enterprise assistant.
            
            Dataset Columns: {columns}
            
            Conversation History:
            {history}
            
            Current Tracked Context: 
            {context}
            
            User's new query: {query}
            
            Instructions:
            1. If general question, answer naturally.
            2. If data question, use the Dataset Columns and Context to provide a realistic response.
            3. Maintain a professional tone.
            
            Response:
            """
        )

    def _get_columns_str(self) -> str:
        return ", ".join(self.df.columns)

    def _format_history_for_prompt(self) -> str:
        recent = self.memory.get_recent_history(3)
        if not recent:
            return "No previous history."
        formatted = []
        for turn in recent:
            formatted.append(f"User: {turn['user']}")
            formatted.append(f"AI: {turn['ai']}")
        return "\n".join(formatted)

    @rate_limiter.handle_429
    def _get_response_with_fallback(self, prompt_text: str) -> str:
        """Chat with intelligent fallback and tracking"""
        
        # 1. Check cache
        cached = response_cache.get(prompt_text, "chat")
        if cached:
            return cached
            
        error = None
        self.fallback.reset()
        
        for attempt in range(4):
            try:
                # 2. Get best provider (first attempt uses smart router, subsequent use fallback)
                if attempt == 0:
                    provider_name = llm_router.get_best_provider(token_counter)
                else:
                    next_provider = self.fallback.get_next_provider()
                    if not next_provider:
                        break
                    provider_name = next_provider['provider']
                    print(f"[SWITCH] Switching to {provider_name} for fallback")

                # Instantiate provider
                llm = get_llm(provider_name, temperature=0, model_name=self.default_model)
                
                # Execute
                response = llm.invoke(prompt_text)
                response_text = response.content.strip()
                
                # 3. Track usage
                token_counter.log_usage(provider_name, prompt_text, response_text)
                
                # 4. Cache response
                response_cache.set(prompt_text, "chat", response_text)
                
                return response_text
                
            except Exception as e:
                error = str(e)
                print(f"[ERROR] Attempt {attempt+1} failed: {error}")
                # Wait before retry
                time.sleep(2 ** attempt)

        # Ultimate fallback if all fail
        return self._generate_fallback_response(prompt_text, self.context.get_context(), error)

    def process_query(self, query: str) -> Dict[str, Any]:
        """Process a natural language query with memory and context."""
        try:
            self.context.update_context(query)
            context_str = self.context.build_context_string()
            history_str = self._format_history_for_prompt()
            cols_str = self._get_columns_str()
            
            prompt_text = self.prompt_template.format(
                history=history_str,
                context=context_str,
                query=query,
                columns=cols_str
            )
            
            response_text = self._get_response_with_fallback(prompt_text)
                
            self.memory.add_interaction(query, response_text, self.context.get_context().copy())
            
            return {
                "response": response_text,
                "context": self.context.get_context().copy(),
                "status": "success"
            }
            
        except Exception as e:
            logger.error(f"Chat Error: {e}")
            return {
                "response": f"Error processing query: {str(e)}",
                "context": self.context.get_context().copy(),
                "status": "error"
            }

    def _generate_fallback_response(self, query: str, context: Dict[str, Any], error: str = "") -> str:
        """Friendly fallback response when API fails"""
        if '429' in error or 'rate limit' in error.lower():
            return "⚠️ **I'm currently experiencing high demand.** I've temporarily switched to a local AI model or hit all rate limits. Please try again in a few minutes."
        return f"⚠️ **I'm having trouble connecting to AI services.** Error: {error[:100]}..."

    def get_history(self) -> List[Dict[str, Any]]:
        return self.memory.get_history()
        
    def clear_conversation(self):
        self.memory.clear_history()
        self.context.clear_context()
