from langgraph.graph import StateGraph, START, END
from schemas import GraphState
from agents import researcher_agent, sector_agent, regulatory_body_agent, regulation_agent, analyst_agent

workflow = StateGraph(GraphState)

workflow.add_node("researcher", researcher_agent)
workflow.add_node("sector_agent", sector_agent)
workflow.add_node("regulatory_body_agent", regulatory_body_agent)
workflow.add_node("regulation_agent", regulation_agent)
workflow.add_node("analyst", analyst_agent)

# researcher and sector_agent run in parallel from START
workflow.add_edge(START, "researcher")
workflow.add_edge(START, "sector_agent")

# sequential regulatory chain
workflow.add_edge("sector_agent", "regulatory_body_agent")
workflow.add_edge("regulatory_body_agent", "regulation_agent")

# analyst waits for both researcher and regulation_agent
workflow.add_edge("researcher", "analyst")
workflow.add_edge("regulation_agent", "analyst")

workflow.add_edge("analyst", END)

app = workflow.compile()
