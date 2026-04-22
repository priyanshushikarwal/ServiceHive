import json
import os
import re
import logging

from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq

logger = logging.getLogger(__name__)

_llm_instance = None


def _get_llm():
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.3)
    return _llm_instance


def _safe_llm_invoke(messages: list, fallback: str = "") -> str:
    try:
        result = _get_llm().invoke(messages)
        return result.content.strip()
    except Exception as e:
        logger.error("LLM call failed: %s", e)
        return fallback


_KNOWLEDGE_PATH = os.path.join(
    os.path.dirname(__file__), "..", "data", "knowledge.json"
)

with open(_KNOWLEDGE_PATH, "r", encoding="utf-8") as _f:
    KNOWLEDGE_BASE: dict = json.load(_f)


def _build_knowledge_context() -> str:
    lines: list[str] = []

    company = KNOWLEDGE_BASE["company"]
    lines.append(f"Company: {company['name']}")
    lines.append(f"Description: {company['description']}")
    lines.append(f"Tagline: {company['tagline']}")
    lines.append("")

    lines.append("═══ PRICING PLANS ═══")
    for product in KNOWLEDGE_BASE["products"]:
        lines.append(f"\n▸ {product['name']} — {product['price']}")
        if product.get("annual_price"):
            lines.append(f"  Annual: {product['annual_price']}")
        for feat in product["features"]:
            lines.append(f"    • {feat}")

    lines.append("\n═══ POLICIES ═══")
    for policy in KNOWLEDGE_BASE["policies"]:
        lines.append(f"\n▸ {policy['topic']}: {policy['detail']}")

    if "faq" in KNOWLEDGE_BASE:
        lines.append("\n═══ FAQ ═══")
        for faq in KNOWLEDGE_BASE["faq"]:
            lines.append(f"\nQ: {faq['question']}")
            lines.append(f"A: {faq['answer']}")

    return "\n".join(lines)


KNOWLEDGE_CONTEXT: str = _build_knowledge_context()


def _format_history(messages: list[dict], last_n: int = 10) -> str:
    if not messages:
        return "(no previous messages)"
    snippet = messages[-last_n:]
    return "\n".join(
        f"{m.get('role', 'unknown').capitalize()}: {m.get('content', '')}"
        for m in snippet
    )


_GREETING_KEYWORDS = {
    "hi", "hello", "hey", "howdy", "hola", "greetings",
    "good morning", "good afternoon", "good evening",
    "what's up", "whats up", "sup", "yo",
    "how are you", "how r u",
}

_HIGH_INTENT_KEYWORDS = {
    "sign up", "signup", "subscribe", "buy", "purchase",
    "get started", "start trial", "i want", "i'd like",
    "interested", "enroll", "register",
}

_PRICING_KEYWORDS = {
    "price", "pricing", "cost", "plan", "plans",
    "feature", "features", "refund", "support",
    "how much", "compare", "trial", "free",
    "basic", "pro", "annual", "monthly",
}


def _keyword_intent(text: str) -> str:
    lower = text.lower().strip()

    for kw in _HIGH_INTENT_KEYWORDS:
        if kw in lower:
            return "high_intent"

    for kw in _PRICING_KEYWORDS:
        if kw in lower:
            return "pricing_query"

    for kw in _GREETING_KEYWORDS:
        if kw in lower:
            return "greeting"

    if len(lower.split()) <= 4:
        return "greeting"
    return "pricing_query"


def intent_node(state: dict) -> dict:
    if state.get("collecting_lead") and not state.get("lead_captured"):
        return {"intent": "high_intent"}

    user_message: str = state["user_message"]
    history = _format_history(state.get("messages", []))

    prompt = (
        "You are an intent classifier for AutoStream, a SaaS video platform.\n\n"
        "Classify the user's message into EXACTLY one of these labels:\n"
        '  • "greeting"       – saying hello, hi, how are you, casual talk\n'
        '  • "pricing_query"  – asking about pricing, plans, features, '
        "support, refunds, policies, comparisons, or any product question\n"
        '  • "high_intent"    – wants to buy, sign up, subscribe, start a trial, '
        "or shows clear purchase/signup intent\n\n"
        f"Conversation history:\n{history}\n\n"
        f'Current message: "{user_message}"\n\n'
        "Reply with ONLY the label. Nothing else."
    )

    raw = _safe_llm_invoke(
        [HumanMessage(content=prompt)],
        fallback="",
    )

    if raw:
        raw = raw.lower()
        if "high_intent" in raw:
            intent = "high_intent"
        elif "pricing" in raw:
            intent = "pricing_query"
        else:
            intent = "greeting"
    else:
        intent = _keyword_intent(user_message)
        logger.warning("Using keyword fallback. Intent: %s", intent)

    return {"intent": intent}


def rag_node(state: dict) -> dict:
    user_message: str = state["user_message"]
    history = _format_history(state.get("messages", []))

    prompt = (
        "You are a knowledgeable and friendly sales assistant for AutoStream.\n\n"
        "Answer the user's question using ONLY the knowledge base below. "
        "Be accurate, concise, and conversational. "
        "If the answer isn't in the knowledge base, say so politely.\n\n"
        f"═══ KNOWLEDGE BASE ═══\n{KNOWLEDGE_CONTEXT}\n═══ END ═══\n\n"
        f"Conversation history:\n{history}\n\n"
        f'User\'s question: "{user_message}"\n\n'
        "Respond helpfully. Format pricing clearly with bullet points where useful. "
        "Keep your tone professional yet warm."
    )

    response = _safe_llm_invoke(
        [HumanMessage(content=prompt)],
        fallback=(
            "Here's our pricing:\n\n"
            "• **Basic Plan** — $29/month: 10 videos, 720p, email support\n"
            "• **Pro Plan** — $79/month: Unlimited videos, 4K, AI captions, 24/7 support\n\n"
            "Both plans include a 14-day free trial! Would you like to get started?"
        ),
    )

    return {"response": response}


def lead_collection_node(state: dict) -> dict:
    lead_info: dict = dict(state.get("lead_info") or {})
    user_message: str = state["user_message"]
    already_collecting: bool = state.get("collecting_lead", False)

    if already_collecting:
        if not lead_info.get("name"):
            extracted = _safe_llm_invoke(
                [
                    HumanMessage(
                        content=(
                            "The user was asked for their name. "
                            f'They replied: "{user_message}"\n'
                            "Extract ONLY the person's name. Reply with the name only."
                        )
                    )
                ],
                fallback=user_message.strip(),
            )
            lead_info["name"] = extracted

        elif not lead_info.get("email"):
            match = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", user_message)
            lead_info["email"] = match.group() if match else user_message.strip()

        elif not lead_info.get("platform"):
            extracted = _safe_llm_invoke(
                [
                    HumanMessage(
                        content=(
                            "The user was asked which content platform they use. "
                            f'They replied: "{user_message}"\n'
                            "Extract ONLY the platform name "
                            "(e.g. YouTube, Instagram, TikTok). "
                            "Reply with the platform name only."
                        )
                    )
                ],
                fallback=user_message.strip(),
            )
            lead_info["platform"] = extracted

    if not lead_info.get("name"):
        response = (
            "Awesome — I'd love to help you get started with AutoStream! 🚀\n"
            "Could you please share your name?"
        )
    elif not lead_info.get("email"):
        response = (
            f"Nice to meet you, {lead_info['name']}! "
            "What's your email address so we can set up your account?"
        )
    elif not lead_info.get("platform"):
        response = (
            "Great! And which platform do you primarily create content for? "
            "(YouTube, Instagram, TikTok, etc.)"
        )
    else:
        response = ""

    return {
        "lead_info": lead_info,
        "collecting_lead": True,
        "response": response,
    }


def tool_node(state: dict) -> dict:
    from tools.lead import mock_lead_capture

    lead = state["lead_info"]
    name = lead.get("name", "")
    email = lead.get("email", "")
    platform = lead.get("platform", "")

    try:
        mock_lead_capture(name, email, platform)
    except Exception as e:
        logger.error("Lead capture failed: %s", e)

    response = (
        f"🎉 You're all set, {name}! I've registered your interest in AutoStream.\n\n"
        f"📧 A confirmation email will be sent to **{email}**.\n"
        f"🎬 We'll tailor your onboarding for **{platform}** content creation.\n\n"
        "Welcome aboard! Our team will reach out shortly to get you started. "
        "Is there anything else I can help with?"
    )

    return {
        "response": response,
        "lead_captured": True,
        "collecting_lead": False,
    }


def response_node(state: dict) -> dict:
    response: str = state.get("response", "")
    intent: str = state.get("intent", "")
    user_message: str = state["user_message"]

    if not response:
        if intent == "greeting":
            history = _format_history(state.get("messages", []))
            prompt = (
                "You are a friendly assistant for AutoStream, "
                "a SaaS video automation platform.\n\n"
                "The user is greeting you. Respond warmly in 1–2 sentences. "
                "Mention that you can help with pricing, features, or signing up.\n\n"
                f"Conversation history:\n{history}\n\n"
                f'User: "{user_message}"'
            )
            response = _safe_llm_invoke(
                [HumanMessage(content=prompt)],
                fallback=(
                    "Hello! 👋 Welcome to AutoStream! "
                    "I can help you with pricing, features, or getting you signed up. "
                    "What would you like to know?"
                ),
            )
        else:
            response = (
                "I'm here to help! Feel free to ask me about AutoStream's "
                "pricing, features, or let me know if you'd like to get started."
            )

    messages = list(state.get("messages", []))
    messages.append({"role": "user", "content": user_message})
    messages.append({"role": "assistant", "content": response})

    return {"messages": messages, "response": response}
