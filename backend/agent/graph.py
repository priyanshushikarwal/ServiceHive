from langgraph.graph import END, START, StateGraph

from agent.nodes import (
    intent_node,
    lead_collection_node,
    rag_node,
    response_node,
    tool_node,
)
from agent.state import AgentState


def _route_after_intent(state: dict) -> str:
    intent = state.get("intent", "")
    if intent == "pricing_query":
        return "rag_node"
    if intent == "high_intent":
        return "lead_collection_node"
    return "response_node"


def _route_after_lead_collection(state: dict) -> str:
    lead = state.get("lead_info", {})
    if lead.get("name") and lead.get("email") and lead.get("platform"):
        return "tool_node"
    return "response_node"


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("intent_node", intent_node)
    graph.add_node("rag_node", rag_node)
    graph.add_node("lead_collection_node", lead_collection_node)
    graph.add_node("tool_node", tool_node)
    graph.add_node("response_node", response_node)

    graph.add_edge(START, "intent_node")

    graph.add_conditional_edges(
        "intent_node",
        _route_after_intent,
        {
            "response_node": "response_node",
            "rag_node": "rag_node",
            "lead_collection_node": "lead_collection_node",
        },
    )

    graph.add_edge("rag_node", "response_node")

    graph.add_conditional_edges(
        "lead_collection_node",
        _route_after_lead_collection,
        {
            "tool_node": "tool_node",
            "response_node": "response_node",
        },
    )

    graph.add_edge("tool_node", "response_node")
    graph.add_edge("response_node", END)

    return graph.compile()


agent_graph = build_graph()
