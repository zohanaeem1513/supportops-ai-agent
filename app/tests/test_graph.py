from app.agent.graph import support_graph
from app.agent.state import AgentState
from app.models import SupportIntent
import asyncio



def run_graph(message: str) -> AgentState:
    initial_state: AgentState = {
        "message": message,
        "session_id": "graph-test-001",
        "intent": None,
        "reply": "",
    }

    return support_graph.invoke(initial_state)


def test_graph_routes_billing_request() -> None:
    result = run_graph("I need a refund for my payment")

    assert result["intent"] == SupportIntent.BILLING
    assert "billing" in result["reply"].lower()


def test_graph_routes_technical_request() -> None:
    result = run_graph("I cannot login because of an error")

    assert result["intent"] == SupportIntent.TECHNICAL
    assert "login fails" in result["reply"].lower()
    assert "Source: SupportOps Login Guide" in result["reply"]


def test_graph_routes_general_request() -> None:
    result = run_graph("What services do you provide?")

    assert result["intent"] == SupportIntent.GENERAL
    assert "general" in result["reply"].lower()




def test_graph_creates_support_ticket() -> None:
    result = run_graph("Please create a support ticket")

    assert result["intent"] == SupportIntent.TICKET
    assert "Support ticket TKT-" in result["reply"]
    assert "Status: open" in result["reply"]    


def test_graph_escalates_out_of_domain_message() -> None:
    result = asyncio.run(
        support_graph.ainvoke(
            {
                "message": "purple banana spaceship",
                "session_id": "out-of-domain-test",
                "intent": None,
                "reply": "",
            }
        )
    )

    assert result["is_out_of_domain"] is True
    assert "not confident" in result["reply"].lower()
    assert "support agent" in result["reply"].lower()    