from fastapi import FastAPI

from app.agent.graph import support_graph
from app.agent.state import AgentState
from app.models import ChatRequest, ChatResponse


app = FastAPI(
    title="SupportOps AI Agent",
    description="An AI-powered customer support assistant.",
    version="0.1.0",
)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "SupportOps AI Agent is running"}


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    initial_state: AgentState = {
        "message": request.message,
        "session_id": request.session_id,
        "intent": None,
        "reply": "",
    }

    result = await support_graph.ainvoke(initial_state)

    detected_intent = result["intent"]

    if detected_intent is None:
        raise RuntimeError("Graph completed without detecting an intent")

    return ChatResponse(
        reply=result["reply"],
        session_id=result["session_id"],
        intent=detected_intent,
    )