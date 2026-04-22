# AutoStream — Conversational AI Agent

A conversational AI agent for **AutoStream**, a SaaS video automation platform. Handles pricing queries (RAG), classifies user intent, and captures leads through a structured flow — orchestrated with **LangGraph**.

## 🏗 Architecture

```
autostream/
├── backend/
│   ├── main.py
│   ├── cli.py
│   ├── agent/
│   │   ├── state.py
│   │   ├── nodes.py
│   │   └── graph.py
│   ├── tools/
│   │   └── lead.py
│   └── data/
│       └── knowledge.json
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── config.js
├── requirements.txt
├── render.yaml
└── README.md
```

### LangGraph Flow

```
START → intent_node ─┬─ greeting      → response_node → END
                     ├─ pricing_query → rag_node → response_node → END
                     └─ high_intent   → lead_collection_node
                                            ├─ missing fields → response_node → END
                                            └─ all collected  → tool_node → response_node → END
```

## 🚀 Local Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get a FREE Groq API key

Go to https://console.groq.com → Sign up → API Keys → Create Key

### 3. Add key to backend/.env

```
GROQ_API_KEY=gsk_your_key_here
```

### 4. Run locally

```bash
cd backend
python3 -m uvicorn main:app --reload --port 8000
```

Open http://localhost:8000

## ☁️ Deployment

### Backend → Render

1. Push code to GitHub
2. Go to https://render.com → New → Web Service
3. Connect your GitHub repo
4. Settings:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r ../requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add Environment Variable: `GROQ_API_KEY` = your key
6. Deploy → Copy the URL (e.g. `https://autostream-api.onrender.com`)

### Frontend → Vercel

1. Go to https://vercel.com → New Project
2. Connect your GitHub repo
3. Settings:
   - **Root Directory**: `frontend`
   - **Framework Preset**: Other
4. Deploy
5. After deploy, update `frontend/config.js`:
   ```js
   const API_BASE_URL = "https://autostream-api.onrender.com";
   ```
6. Redeploy on Vercel

## 🔌 API

### POST /chat

```bash
curl -X POST https://your-render-url.onrender.com/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What are your plans?", "session_id": "test-123"}'
```

## 💬 Example Conversation

```
You: Hi
Agent: Hello! Welcome to AutoStream!

You: What are your plans?
Agent: Basic Plan — $29/month | Pro Plan — $79/month ...

You: I want the Pro plan
Agent: Could you share your name?

You: Priyanshu
Agent: What's your email?

You: test@gmail.com
Agent: Which platform?

You: YouTube
Agent: 🎉 You're all set!
```

## 🧠 Features

| Feature | Details |
|---------|---------|
| Intent Classification | LLM-powered (greeting, pricing_query, high_intent) |
| RAG | Local JSON knowledge base |
| State Management | Persists across 5-6+ turns |
| Lead Capture | name → email → platform → tool call |
| LLM | Groq Llama 3.3 70B (free) |
| Frontend | Dark-themed responsive chat UI |

## 🏛 Architecture Explanation

**Why LangGraph?**

LangGraph was chosen over plain LangChain chains because the conversation flow requires **conditional branching** and **stateful multi-turn logic** — things that linear chains cannot handle cleanly. LangGraph models the agent as a **directed graph** where each node performs a single responsibility (intent classification, RAG retrieval, lead collection, tool execution, response generation) and edges define the routing logic. This makes the flow explicit, testable, and easy to extend — adding a new intent just means adding a node and an edge.

**How State is Managed**

State is defined as a `TypedDict` (`AgentState`) containing `messages`, `intent`, `lead_info`, `collecting_lead`, and `lead_captured`. Each graph node receives the full state and returns a **partial update** — LangGraph merges these updates automatically. Across API calls, the state is persisted in an **in-memory session store** (`sessions` dict in `main.py`), keyed by a `session_id` that the frontend generates per browser tab. This ensures conversation history, lead fields, and flow flags survive across 5–6+ turns without any data loss. The `messages` list grows with each turn, and the last 10 messages are passed as context to the LLM for continuity.

## 📱 WhatsApp Deployment

**How to integrate this agent with WhatsApp using Webhooks:**

1. **WhatsApp Business API**: Register with a provider like **Twilio** or **Meta's Cloud API** to get a WhatsApp-enabled phone number and API credentials.

2. **Webhook Endpoint**: Create a new FastAPI route (e.g., `POST /webhook/whatsapp`) that receives incoming WhatsApp messages. Twilio sends a POST request with the user's phone number (`From`), message body (`Body`), and metadata.

3. **Session Mapping**: Use the sender's **phone number as the session_id** (instead of a UUID). This maps each WhatsApp user to their conversation state in the `sessions` dict, maintaining context across turns.

4. **Processing Flow**:
   ```
   WhatsApp Message → Twilio Webhook → POST /webhook/whatsapp
   → Extract phone number + message body
   → Invoke agent_graph with state keyed by phone number
   → Get agent response
   → Send reply via Twilio API → WhatsApp User
   ```

5. **Reply via API**: After the agent generates a response, call the Twilio Messages API (or Meta's API) to send the reply back to the user's WhatsApp number.

6. **Webhook Verification**: For Meta's API, implement a `GET /webhook/whatsapp` endpoint that returns a verification token during the initial webhook registration.

This approach requires **no changes to the core agent logic** — only a new webhook route and a Twilio/Meta API integration layer for message ingestion and delivery.

## 📝 License

MIT
