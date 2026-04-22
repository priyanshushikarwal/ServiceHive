import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

load_dotenv()

from agent.graph import agent_graph
from agent.state import create_initial_state

app = FastAPI(
    title="AutoStream AI Agent",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sessions: dict[str, dict] = {}


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())

    if session_id not in sessions:
        sessions[session_id] = create_initial_state()

    state = sessions[session_id]

    state["user_message"] = request.message
    state["response"] = ""

    result = agent_graph.invoke(state)

    sessions[session_id] = {
        "messages": result.get("messages", []),
        "user_message": "",
        "intent": result.get("intent", ""),
        "lead_info": result.get("lead_info", state.get("lead_info", {})),
        "response": "",
        "collecting_lead": result.get("collecting_lead", False),
        "lead_captured": result.get("lead_captured", False),
    }

    return ChatResponse(
        response=result.get("response", "Sorry, something went wrong."),
        session_id=session_id,
    )


@app.get("/health")
async def health():
    return {"status": "ok", "service": "AutoStream AI Agent"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
