from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
import os

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    next_step: str

# In a real enterprise app, we'd wrap these as fully independent agents.
# Here we define the graph logic for our Multi-Agent Orchestration

def build_orchestrator_graph(llm: ChatOpenAI):
    
    def planner_agent(state: AgentState):
        """Breaks down complex questions."""
        messages = state['messages']
        # Very simplified mock behavior for the graph
        prompt = [HumanMessage(content=f"As a Planner Agent, outline steps for: {messages[-1].content}")]
        res = llm.invoke(prompt)
        return {"messages": [AIMessage(content=f"PLANNER: {res.content}")], "next_step": "analyst"}

    def analyst_agent(state: AgentState):
        """Analyzes data and executes SQL (mocked)."""
        prompt = [HumanMessage(content="As a Data Analyst, look at the plan and extract insights from the data.")]
        res = llm.invoke(prompt)
        return {"messages": [AIMessage(content=f"ANALYST: Analyzed metrics. {res.content}")], "next_step": "reporter"}

    def reporter_agent(state: AgentState):
        """Formats the final executive summary."""
        prompt = [HumanMessage(content="As a Reporter Agent, write a final executive summary based on the analyst's findings.")]
        res = llm.invoke(prompt)
        return {"messages": [AIMessage(content=f"EXECUTIVE REPORT: {res.content}")], "next_step": "end"}
        
    def orchestrator_router(state: AgentState):
        # A smart orchestrator would decide the next node using LLM routing.
        # We simulate the linear flow here for Phase 1.
        if state.get("next_step") == "analyst":
            return "analyst"
        elif state.get("next_step") == "reporter":
            return "reporter"
        elif state.get("next_step") == "end":
            return END
        return "planner" # default start

    workflow = StateGraph(AgentState)
    
    workflow.add_node("planner", planner_agent)
    workflow.add_node("analyst", analyst_agent)
    workflow.add_node("reporter", reporter_agent)
    
    workflow.set_entry_point("planner")
    
    workflow.add_conditional_edges("planner", orchestrator_router, {"analyst": "analyst"})
    workflow.add_conditional_edges("analyst", orchestrator_router, {"reporter": "reporter"})
    workflow.add_conditional_edges("reporter", orchestrator_router, {END: END})
    
    return workflow.compile()
