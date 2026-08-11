import os
import json
from app.services.llm.executor import llm_executor

class ChartAgent:
    def __init__(self):
        self.executor = llm_executor

    def generate_chart(self, data: list, chart_type: str) -> dict:
        if os.getenv("GROQ_API_KEY", "dummy-key") == "dummy-key":
            # Mock chart
            return {
                "data": [{"type": "bar", "x": ["Item A", "Item B"], "y": [10, 20]}],
                "layout": {"title": "Mock Data Chart"}
            }
            
        prompt = f"""
        Given this data and chart_type, output a valid Plotly configuration JSON dictionary (containing "data" and "layout" keys).
        
        Data: {str(data)[:2000]} # Truncated for safety
        Chart Type: {chart_type}
        
        Output only a valid JSON object. No explanation. No markdown formatting.
        """
        
        try:
            content = self.executor.invoke(prompt, cache_domain="chart")
            start_idx = content.find('{')
            end_idx = content.rfind('}')
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx:end_idx+1]
                return json.loads(json_str, strict=False)
            else:
                return json.loads(content, strict=False)
        except Exception:
            return {}
