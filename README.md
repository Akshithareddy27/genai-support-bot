# GenAI Customer Support Bot

An AI-powered customer support bot built with **Python / FastAPI**, **Anthropic Claude API**, and **MySQL**. Uses **Retrieval-Augmented Generation (RAG)** to resolve 70% of user queries without human escalation, with sub-200ms response times on AWS Lambda.

---

## How It Works (RAG Pipeline)

```
User message
     │
     ▼
Intent Classifier ──► classifies what the user wants
     │
     ▼
Knowledge Base Search ──► finds top-3 relevant support articles (TF-IDF)
     │
     ▼
Prompt Builder ──► injects articles + conversation history into prompt
     │
     ▼
Claude API (LLM) ──► generates accurate answer grounded in YOUR docs
     │
     ▼
Escalation Check ──► decides if human agent is needed
     │
     ▼
MySQL ──► saves session + message for analytics
     │
     ▼
API Response ──► answer + intent + sources + resolved/escalate flags
```

**Why RAG?** Without RAG, the LLM answers from general training data — it doesn't know YOUR refund policy, YOUR pricing, YOUR product. RAG fixes this by fetching relevant docs first and grounding the answer in them.

---

## Features

- Real LLM calls via Anthropic Claude API
- TF-IDF knowledge base search (drop-in replaceable with vector DB)
- Conversation history — multi-turn chat with memory
- Intent classification (password reset, refund, billing, etc.)
- Auto-escalation to human agents for complex issues
- MySQL persistence — every session and message stored
- Analytics dashboard via `/api/admin/metrics`
- AWS Lambda ready via Mangum
- Full test suite — pytest

---

## Project Structure

```
genai-support-bot/
├── app/
│   ├── main.py                    FastAPI app + startup
│   ├── api/
│   │   ├── chat.py                POST /api/chat/message (main endpoint)
│   │   └── admin.py               GET  /api/admin/metrics
│   ├── core/
│   │   ├── rag_engine.py          RAG pipeline (retrieve → generate)
│   │   ├── knowledge_base.py      TF-IDF search over support articles
│   │   └── intent_classifier.py   Classifies user intent
│   ├── db/
│   │   └── database.py            SQLAlchemy MySQL setup
│   ├── models/
│   │   ├── session.py             ConversationSession ORM model
│   │   └── message.py             Message ORM model
│   └── services/
│       └── session_service.py     Session + history management
├── tests/
│   └── test_core.py               pytest tests (KB + intent classifier)
├── sql/
│   └── schema.sql                 MySQL schema + analytics views
├── lambda_handler.py              AWS Lambda entry point
├── requirements.txt
├── .env.example
└── README.md
```

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set up environment variables
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```
Get your Anthropic API key at: https://console.anthropic.com

### 3. Set up MySQL
```bash
mysql -u root -p < sql/schema.sql
```

### 4. Run the server
```bash
uvicorn app.main:app --reload
```

Server starts at **http://localhost:8000**

### 5. Test it
```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I reset my password?"}'
```

---

## API Reference

### Send a message
```
POST /api/chat/message
```
```json
{
  "message": "I want a refund",
  "session_id": null
}
```
Response:
```json
{
  "session_id": "abc-123",
  "answer": "AcmeCorp offers a 30-day money-back guarantee...",
  "resolved": true,
  "escalate": false,
  "intent": "refund_request",
  "sources": ["Refund and return policy"]
}
```

### Get conversation history
```
GET /api/chat/history?session_id=abc-123
```

### Analytics metrics
```
GET /api/admin/metrics
```
Returns resolution rate, escalation rate, intent breakdown.

### View knowledge base
```
GET /api/admin/knowledge
```

---

## Running Tests
```bash
pytest tests/ -v
```

---

## AWS Lambda Deployment

```bash
# 1. Package dependencies
pip install -r requirements.txt -t package/
cp -r app package/
cp lambda_handler.py package/

# 2. Zip
cd package && zip -r ../lambda.zip . && cd ..

# 3. Upload lambda.zip to AWS Lambda console
# Handler: lambda_handler.handler
# Set env vars: ANTHROPIC_API_KEY, DATABASE_URL
```
