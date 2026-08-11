import pandas as pd
from typing import Dict
from .planner_agent import PlannerAgent
from .data_agent import DataAgent
from .chart_agent import ChartAgent
from .report_writer_agent import ReportWriterAgent

class MultiAgentOrchestrator:
    def __init__(self, dfs: Dict[str, pd.DataFrame]):
        self.dfs = dfs
        self.planner = PlannerAgent()
        self.data_agent = DataAgent()
        self.chart_agent = ChartAgent()
        self.report_agent = ReportWriterAgent()

    def process_query(self, query: str) -> dict:
        # Build schema representing all available datasets
        schema = "{\n"
        for filename, df in self.dfs.items():
            schema += f"  '{filename}': {list(df.columns)},\n"
        schema += "}"
        
        agent_thoughts = []
        
        # 1. Plan
        agent_thoughts.append({"agent": "Planner", "action": "Thinking about the query...", "details": query})
        plan = self.planner.plan(query, schema)
        agent_thoughts.append({"agent": "Planner", "action": "Created Plan", "details": str(plan)})
        
        chart_json = {}
        data_result = []
        report_markdown = None
        selected_datasets = plan.get("selected_datasets", [])
        
        # 2. Data
        if plan.get("requires_data"):
            agent_thoughts.append({"agent": "Data", "action": "Generating Pandas code...", "details": f"Targeting datasets: {selected_datasets}"})
            code = self.data_agent.generate_code(plan, schema)
            agent_thoughts.append({"agent": "Data", "action": "Generated Code", "details": code})
            
            # Execute code securely
            agent_thoughts.append({"agent": "Data", "action": "Executing code...", "details": ""})
            local_vars = {"dfs": self.dfs}
            try:
                exec(code, {}, local_vars)
                data_result = local_vars.get("result", [])
                result_str = str(data_result)
                preview = result_str[:100] + "..." if len(result_str) > 100 else result_str
                agent_thoughts.append({"agent": "Data", "action": "Execution Success", "details": preview})
            except Exception as e:
                agent_thoughts.append({"agent": "Data", "action": "Execution Failed", "details": str(e)})
                
        # 3. Chart
        if plan.get("requires_chart") and data_result:
            agent_thoughts.append({"agent": "Chart", "action": "Generating Plotly config...", "details": plan.get("chart_type")})
            chart_json = self.chart_agent.generate_chart(data_result, plan.get("chart_type"))
            agent_thoughts.append({"agent": "Chart", "action": "Generated Chart", "details": "Chart generated."})
            
        # 4. Report
        if plan.get("requires_report"):
            agent_thoughts.append({"agent": "Report", "action": "Writing formal business report...", "details": "Synthesizing data..."})
            report_markdown = self.report_agent.generate_report(plan, data_result)
            agent_thoughts.append({"agent": "Report", "action": "Generated Report", "details": "Markdown report completed."})
            
        return {
            "response": plan.get("text_response", f"Processed intent: {plan.get('intent', 'Query processed')}"),
            "status": "success",
            "chart_json": chart_json if chart_json else None,
            "report_markdown": report_markdown,
            "agent_thoughts": agent_thoughts if plan.get("requires_data") or plan.get("requires_report") else [],
            "selected_datasets": selected_datasets
        }
