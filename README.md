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

## 📝 License

MIT
