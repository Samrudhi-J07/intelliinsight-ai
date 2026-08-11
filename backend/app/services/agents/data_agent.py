import os
from app.services.llm.executor import llm_executor

class DataAgent:
    def __init__(self):
        self.executor = llm_executor

    def generate_code(self, plan: dict, schema: str) -> str:
        if os.getenv("GROQ_API_KEY", "dummy-key") == "dummy-key":
            return "result = list(dfs.values())[0].head(5).to_dict(orient='records') if dfs else []"
            
        prompt = f"""
        Given the plan and the schemas of available datasets, write a Python Pandas snippet to compute the result.
        
        CRITICAL:
        0. The `dfs` dictionary ALREADY EXISTS in the local environment and contains the loaded pandas DataFrames. DO NOT import pandas and DO NOT use `pd.read_csv()`. Just access `dfs['filename.csv']` directly!
        1. You MUST assign the final output to a variable named `result`.
        2. The `result` MUST be a list of dictionaries (JSON serializable).
        3. If your operation returns a DataFrame or Series, you MUST chain `.reset_index().to_dict(orient='records')` at the end!
        Example: `result = dfs['mock_enterprise_data.csv'].groupby('region')['sales'].sum().reset_index().to_dict(orient='records')`
        
        Plan: {plan}
        Schemas: {schema}
        
        Only output the raw Python code, no markdown block and no explanation.
        """
        
        try:
            content = self.executor.invoke(prompt, cache_domain="data")
            if "```python" in content:
                content = content.split("```python")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            return content.strip()
        except Exception:
            return "result = []"
