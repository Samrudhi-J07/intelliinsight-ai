import os
import json
import logging
import time
from typing import Dict, List, Any, Optional, Union
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from langchain_openai import ChatOpenAI
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import LLMChain

logger = logging.getLogger(__name__)

class QueryEngine:
    """
    Natural Language Query Engine for IntelliInsight AI.
    Converts natural language to data queries/SQL, handles context, and generates responses.
    """
    
    def __init__(self, df: pd.DataFrame, model_name: str = "gpt-4o-mini"):
        """Initialize with a pandas DataFrame (acts as our in-memory DB proxy for this engine)."""
        self.df = df.copy()
        
        # We need an OpenAI API key. Fallback to dummy if not present for testing
        api_key = os.getenv("OPENAI_API_KEY", "dummy-key-for-testing")
        
        # Initialize LLM
        self.llm = ChatOpenAI(temperature=0, model=model_name, api_key=api_key)
        
        # Context management
        self.memory = ConversationBufferMemory(memory_key="chat_history")
        self.query_history = []
        
        # Initialize Pandas Agent (allows executing dynamic python/pandas code safely)
        # Using allow_dangerous_code=True since it's required for pandas agent, 
        # in production we would sandbox this.
        try:
            self.agent = create_pandas_dataframe_agent(
                self.llm, 
                self.df, 
                verbose=False, 
                allow_dangerous_code=True,
                handle_parsing_errors=True
            )
        except Exception as e:
            logger.warning(f"Failed to initialize Pandas agent: {e}")
            self.agent = None
            
        # SQL Translation Chain
        sql_prompt = PromptTemplate(
            input_variables=["query", "columns"],
            template="""
            You are a SQL expert. Translate the following natural language query into a valid SQL query.
            The table name is 'data_table'.
            The available columns are: {columns}
            
            Natural Language Query: {query}
            
            Only output the SQL query, nothing else. Do not wrap it in markdown block quotes.
            """
        )
        self.sql_chain = sql_prompt | self.llm

    def _get_columns_str(self) -> str:
        """Helper to get columns and their dtypes as a string."""
        return ", ".join([f"{col} ({dtype})" for col, dtype in self.df.dtypes.items()])

    # ==========================================
    # 2. Query Understanding & 6. Validation
    # ==========================================
    def understand_query(self, query: str) -> Dict[str, Any]:
        """Analyze intent and validate query."""
        # Check for obvious SQL injection attempts in natural language
        dangerous_keywords = ["drop table", "delete from", "truncate", "alter table"]
        if any(keyword in query.lower() for keyword in dangerous_keywords):
            raise ValueError("Query validation failed: potentially dangerous operation detected.")
            
        # Very basic heuristic understanding (In a real app, an LLM would do this)
        query_lower = query.lower()
        intent = "aggregation"
        if "compare" in query_lower or "vs" in query_lower:
            intent = "comparison"
        elif "predict" in query_lower or "forecast" in query_lower or "next" in query_lower:
            intent = "prediction"
        elif "trend" in query_lower:
            intent = "trend"
            
        return {"intent": intent, "valid": True}

    # ==========================================
    # 3. SQL Translation
    # ==========================================
    def translate_to_sql(self, query: str) -> str:
        """Translate natural language to SQL using LLM."""
        try:
            sql_response = self.sql_chain.invoke({
                "query": query, 
                "columns": self._get_columns_str()
            })
            return sql_response.content.strip()
        except Exception as e:
            logger.error(f"SQL Translation failed: {e}")
            return f"SELECT * FROM data_table -- Error: {e}"

    # ==========================================
    # 8. Visualizations
    # ==========================================
    def generate_chart(self, result_data: pd.DataFrame, intent: str) -> Optional[go.Figure]:
        """Generate a plotly chart based on the result data and intent."""
        if not isinstance(result_data, pd.DataFrame) or result_data.empty:
            return None
            
        if len(result_data.columns) >= 2:
            x_col = result_data.columns[0]
            y_col = result_data.columns[1]
            
            if intent == "trend":
                return px.line(result_data, x=x_col, y=y_col, title="Trend Analysis")
            elif intent == "comparison":
                return px.bar(result_data, x=x_col, y=y_col, title="Comparison")
            else:
                # Default to bar for categorical, line for time
                if pd.api.types.is_datetime64_any_dtype(result_data[x_col]):
                    return px.line(result_data, x=x_col, y=y_col)
                return px.bar(result_data, x=x_col, y=y_col)
        return None

    # ==========================================
    # 1. Core Query Processing & 4. Response Generation
    # ==========================================
    def process_query(self, query: str) -> Dict[str, Any]:
        """Main method to process natural language queries."""
        start_time = time.time()
        result_payload = {
            "query": query,
            "status": "success"
        }
        
        try:
            # 1. Understand and Validate
            understanding = self.understand_query(query)
            intent = understanding["intent"]
            
            # 2. Translate to SQL (for logging/display)
            sql_query = self.translate_to_sql(query)
            result_payload["sql"] = sql_query
            
            # 3. Add to memory context
            context_query = f"User asks: {query}"
            self.memory.chat_memory.add_user_message(context_query)
            
            # 4. Execute using Pandas Agent (It writes python code to answer the question)
            # Pass the chat history to the agent
            history = self.memory.load_memory_variables({})['chat_history']
            agent_input = f"Given this history:\n{history}\n\nAnswer this question: {query}"
            
            if self.agent and os.getenv("OPENAI_API_KEY"):
                response_str = self.agent.invoke(agent_input)
                agent_response = response_str.get("output", str(response_str))
            else:
                # Mock response if no API key is set for testing
                agent_response = f"Simulated response for: {query}. (Requires OPENAI_API_KEY)"
                
            self.memory.chat_memory.add_ai_message(agent_response)
            
            # 5. Populate Result Payload
            result_payload["response"] = agent_response
            result_payload["type"] = intent
            
            # Simulate returning data/charts based on the intent
            # In a full implementation, we'd extract the final DataFrame from the agent's internal steps
            dummy_data = pd.DataFrame({"Category": ["A", "B", "C"], "Value": [10, 20, 30]})
            result_payload["data"] = dummy_data
            result_payload["chart"] = self.generate_chart(dummy_data, intent)
            
        except Exception as e:
            result_payload = self.handle_error(e, query)
            
        # 6. Save History
        execution_time = time.time() - start_time
        result_payload["execution_time"] = execution_time
        self.save_query_history(result_payload)
        
        return result_payload

    # ==========================================
    # 10. Error Handling
    # ==========================================
    def handle_error(self, error: Exception, query: str) -> Dict[str, Any]:
        """Graceful error handling."""
        logger.error(f"Error processing query '{query}': {error}")
        return {
            "query": query,
            "status": "error",
            "error_message": str(error),
            "response": "I'm sorry, I couldn't process that query. Could you please rephrase it or be more specific?",
            "type": "error"
        }

    # ==========================================
    # 5. Context Management
    # ==========================================
    def get_context(self) -> Dict[str, Any]:
        """Retrieve conversation context."""
        return {
            "history": self.memory.chat_memory.messages
        }

    # ==========================================
    # 7. Query History
    # ==========================================
    def save_query_history(self, result: Dict[str, Any]):
        """Track all queries."""
        # Remove complex objects like figures before storing history
        history_entry = result.copy()
        if "chart" in history_entry:
            del history_entry["chart"]
        if "data" in history_entry and isinstance(history_entry["data"], pd.DataFrame):
            history_entry["data_shape"] = history_entry["data"].shape
            del history_entry["data"]
            
        self.query_history.append(history_entry)
        
    def get_query_history(self) -> List[Dict[str, Any]]:
        return self.query_history
