from fastapi import FastAPI, HTTPException, status
from app.agent.ticket_store import ticket_store
from app.agent.graph import support_graph
from app.agent.sqlite_memory import conversation_memory
from app.agent.state import AgentState
from app.models import (
    ChatRequest,
    ChatResponse,
    ConversationHistoryResponse,
    TicketCreateRequest,
    TicketResponse,
)
from uuid import uuid4
import logging
import time

from fastapi import FastAPI, Request

from app.logging_config import configure_logging
from fastapi.responses import JSONResponse


configure_logging()
logger = logging.getLogger("supportops.api")


app = FastAPI(
    title="SupportOps AI Agent",
    description="An AI-powered customer support assistant.",
    version="0.1.0",
)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Create a unique ID for this request
    request_id = str(uuid4())

    # Store it inside the request
    request.state.request_id = request_id

    start_time = time.perf_counter()

    logger.info(
        "Request started | request_id=%s | method=%s | path=%s",
        request_id,
        request.method,
        request.url.path,
    )

    try:
        response = await call_next(request)

    except Exception:
        duration_ms = (
            time.perf_counter() - start_time
        ) * 1000

        logger.exception(
            "Request failed | request_id=%s | method=%s | "
            "path=%s | duration_ms=%.2f",
            request_id,
            request.method,
            request.url.path,
            duration_ms,
        )
        raise

    duration_ms = (
        time.perf_counter() - start_time
    ) * 1000

    logger.info(
        "Request completed | request_id=%s | method=%s | "
        "path=%s | status=%s | duration_ms=%.2f",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )

    # Send the same ID back in the response header
    response.headers["X-Request-ID"] = request_id

    return response
@app.exception_handler(Exception)
async def handle_unexpected_error(
    request: Request,
    error: Exception,
) -> JSONResponse:
    request_id = request.state.request_id

    return JSONResponse(
        status_code=500,
        content={
            "detail": (
                "An unexpected server error occurred. "
                "Please try again later."
            )
        },
        headers={
            "X-Request-ID": request_id,
        },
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
@app.post(
    "/tickets",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_ticket(
    request: TicketCreateRequest,
) -> TicketResponse:
    return ticket_store.create_ticket(request)


@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse,
)
async def get_ticket(
    ticket_id: str,
) -> TicketResponse:
    ticket = ticket_store.get_ticket(ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    return ticket