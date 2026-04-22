from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class LeadInfo(TypedDict, total=False):
    name: Optional[str]
    email: Optional[str]
    platform: Optional[str]


class AgentState(TypedDict, total=False):
    messages: List[Dict[str, str]]
    user_message: str
    intent: str
    lead_info: LeadInfo
    response: str
    collecting_lead: bool
    lead_captured: bool


def create_initial_state() -> dict:
    return {
        "messages": [],
        "user_message": "",
        "intent": "",
        "lead_info": {
            "name": None,
            "email": None,
            "platform": None,
        },
        "response": "",
        "collecting_lead": False,
        "lead_captured": False,
    }
