from typing import Literal

from langgraph.graph import END, START, StateGraph

from app.agent.nodes import (
    billing_response,
    classify_intent,
    general_response,
    technical_response,
    ticket_response,
    escalation_response,
)
from app.agent.state import AgentState
from app.models import SupportIntent


def route_by_intent(
    state: AgentState,
) -> Literal[
    "billing_response",
    "technical_response",
    "general_response",
    "ticket_response",
    "escalation_response",
]:
    if state.get("is_out_of_domain", False):
        return "escalation_response"
    intent = state["intent"]

    if intent == SupportIntent.BILLING:
        return "billing_response"

    if intent == SupportIntent.TECHNICAL:
        return "technical_response"

    if intent == SupportIntent.TICKET:
        return "ticket_response"

    return "general_response"


graph_builder = StateGraph(AgentState)

graph_builder.add_node("classify_intent", classify_intent)
graph_builder.add_node("billing_response", billing_response)
graph_builder.add_node("technical_response", technical_response)
graph_builder.add_node("general_response", general_response)
graph_builder.add_node("ticket_response", ticket_response)
graph_builder.add_node( "escalation_response", escalation_response)

graph_builder.add_edge(START, "classify_intent")

graph_builder.add_conditional_edges(
    "classify_intent",
    route_by_intent,
    {
        "billing_response": "billing_response",
        "technical_response": "technical_response",
        "general_response": "general_response",
        "ticket_response": "ticket_response",
        "escalation_response": "escalation_response",
    },
)

graph_builder.add_edge("billing_response", END)
graph_builder.add_edge("technical_response", END)
graph_builder.add_edge("general_response", END)
graph_builder.add_edge("ticket_response", END)
graph_builder.add_edge("escalation_response", END)

support_graph = graph_builder.compile()