import os
import json
from app.services.llm.executor import llm_executor

class PlannerAgent:
    def __init__(self):
        self.executor = llm_executor

    def plan(self, query: str, schema: str) -> dict:
        is_greeting = query.strip().lower() in ["hi", "hello", "hey", "good morning", "good afternoon"]
        
        is_report = "[Format:" in query or "report" in query.lower()
        
        if os.getenv("GROQ_API_KEY", "dummy-key") == "dummy-key" or is_greeting:
            if is_greeting:
                return {
                    "requires_data": False,
                    "requires_chart": False,
                    "requires_report": False,
                    "intent": "Greeting",
                    "text_response": "Hello! I am IntelliInsight Autonomous Agent. How can I help you analyze your data today?",
                    "chart_type": "none",
                    "selected_datasets": []
                }
            return {
                "requires_data": True,
                "requires_chart": True,
                "requires_report": is_report,
                "intent": "mocked planning for data analysis",
                "text_response": f"Here is the data analysis for: {query.split('] ')[-1] if '] ' in query else query}",
                "chart_type": "bar",
                "selected_datasets": ["mock_enterprise_data.csv"]
            }
            
        prompt = f"""
        You are a planning agent. Given the user query and a dictionary mapping available dataset filenames to their column schemas, output a JSON object with:
        - "requires_data": boolean (whether we need to process data for this)
        - "requires_chart": boolean (whether we should show a chart)
        - "requires_report": boolean (whether the user explicitly wants a formal report generated)
        - "intent": string (short description of what to do)
        - "text_response": string (A conversational, highly interactive response formatted in Markdown. You MUST include a theoretical explanation of the concepts involved (e.g., how anomaly detection works), provide your analysis in bullet points, and offer actionable suggestions based on the request. State which datasets you selected.)
        - "chart_type": string (e.g. "bar", "line", "scatter", "pie", or "none")
        - "selected_datasets": array of strings (the specific filenames from the schema that contain the necessary columns to answer this query)
        
        CRITICAL JSON RULES:
        1. Output ONLY a valid JSON object.
        2. ALL newlines inside strings MUST be escaped as \\n. DO NOT output literal line breaks (do not press Enter) inside the JSON string values. 
        3. DO NOT use unescaped double quotes inside the text_response.
        
        Query: {query}
        Schemas: {schema}
        """
        
        try:
            content = self.executor.invoke(prompt, cache_domain="planner")
            start_idx = content.find('{')
            end_idx = content.rfind('}')
            
            json_str = content[start_idx:end_idx+1] if start_idx != -1 and end_idx != -1 else content
            
            try:
                return json.loads(json_str, strict=False)
            except json.JSONDecodeError:
                import re
                # Fix invalid escapes like \e, \s, etc.
                json_str = re.sub(r'\\([^"\\/bfnrtu])', r'\1', json_str)
                return json.loads(json_str, strict=False)

        except Exception as e:
            # When all LLMs fail (e.g. rate limit exhausted and no local Ollama), return mock response
            return {
                "requires_data": True,
                "requires_chart": True,
                "requires_report": False,
                "intent": "mocked planning due to API failure",
                "text_response": f"⚠️ **API Rate Limit Exceeded or Offline.**\n\nI am currently operating in offline mock mode because the Groq API rate limit was reached and no local Ollama server is running. Here is a theoretical analysis for your query: **{query}**\n\n- The requested dataset contains important patterns.\n- You can explore the mocked chart below.",
                "chart_type": "bar",
                "selected_datasets": []
            }
