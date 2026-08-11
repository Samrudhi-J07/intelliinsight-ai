import os
from app.services.llm.executor import llm_executor

class ReportWriterAgent:
    def __init__(self):
        self.executor = llm_executor

    def generate_report(self, plan: dict, data: list) -> str:
        prompt = f"""
        You are an expert Data Analyst and Business Consultant.
        Your task is to generate a comprehensive, formal, and professional Business Report based on the provided data.
        
        The user's original intent was: {plan.get('intent')}
        
        Here is the data generated from the analysis:
        {str(data)[:2000]} # Truncated for token limits if necessary
        
        REPORT STRUCTURE:
        # 📊 Executive Summary
        (Overview, key findings, and high-level recommendations)
        
        # 📈 Detailed Analysis
        (Trends, patterns, and insights from the data)
        
        # 💡 Recommendations
        (Actionable steps based on the findings)
        
        # 📎 Appendix
        (Data context and methodology)
        
        Use Markdown formatting. Be authoritative, data-driven, and clear.
        Output ONLY the markdown report.
        """
        
        if os.getenv("GROQ_API_KEY", "dummy-key") == "dummy-key":
            return f"""# 📊 Executive Summary
This report was automatically generated based on your request. Overall, the recent data trends show positive growth across key metrics, with some areas requiring attention.

# 📈 Detailed Analysis
* **Sales Growth:** We have observed a steady 12% increase month-over-month.
* **Customer Retention:** Churn rates have dropped by 1.5%.
* **Operational Efficiency:** Delivery times have improved slightly.

*Note: This is a generated sample because the Groq API key is currently mocked in development.*

# 💡 Recommendations
1. **Invest in Marketing:** Capitalize on the current upward trend.
2. **Optimize Supply Chain:** Further reduce delivery delays.
3. **Enhance Customer Support:** Maintain the low churn rate through proactive outreach.

# 📎 Appendix
**Intent:** {plan.get('intent')}
**Data Sample:** {str(data)[:100]}...
"""
            
        try:
            content = self.executor.invoke(prompt, cache_domain="report")
            return content
        except Exception as e:
            return f"# ⚠️ Report Generation Failed\n\nError: {e}"
