from fastapi import FastAPI

from app.agent.graph import support_graph
from app.agent.sqlite_memory import conversation_memory
from app.agent.state import AgentState
from app.models import (
    ChatRequest,
    ChatResponse,
    ConversationHistoryResponse,
)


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

@app.get(
    "/sessions/{session_id}/history",
    response_model=ConversationHistoryResponse,
)
async def get_conversation_history(
    session_id: str,
) -> ConversationHistoryResponse:
    messages = conversation_memory.get_messages(session_id)

    return ConversationHistoryResponse(
        session_id=session_id,
        messages=messages,
    )   
@app.delete("/sessions/{session_id}/history")
async def clear_conversation_history(
    session_id: str,
) -> dict[str, str]:
    conversation_memory.clear(session_id)

    return {
        "message": "Conversation history cleared",
        "session_id": session_id,
    }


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

    conversation_memory.add_message(
        request.session_id,
        "user",
        request.message,
    )
    conversation_memory.add_message(
        request.session_id,
        "assistant",
        result["reply"],
    )

    return ChatResponse(
        reply=result["reply"],
        session_id=result["session_id"],
        intent=detected_intent,
    )