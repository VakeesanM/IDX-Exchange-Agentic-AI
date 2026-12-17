# IDX Exchange: Agentic AI Real Estate Assistant

A conversational, multi-agent real estate assistant built on OpenClaw during an Agentic AI Engineer internship (Fall 2026). It turns natural-language conversations into property searches, personalized recommendations, and market insights by combining multi-turn search, retrieval-augmented generation (RAG), semantic similarity, and human-approved email delivery.

## Highlights

- **Multi-agent orchestration:** Four specialized agents working asynchronously
- **Conversational search:** Filters that persist and refine across turns
- **Hybrid recommendations:** Structured features blended with semantic embeddings
- **Grounded answers:** RAG with hybrid retrieval
- **Human-in-the-loop safety:** No email is sent without explicit user approval

## Setup

Create a `.env` file with the following variables:

```env
OPENAI_API_KEY=???
MYSQL_HOST=localhost
MYSQL_USER=???
MYSQL_PASSWORD=???
MYSQL_DATABASE=idx_exchange
EMAIL_USER=???
EMAIL_PASSWORD=???
```

Then clone, install, and build:

```bash
git clone https://github.com/openclaw/openclaw.git
git clone https://github.com/VakeesanM/IDX-Exchange-Agentic-AI.git
cp -r IDX-Exchange-Agentic-AI/skills/. openclaw/skills/
cd openclaw
pnpm install
pnpm build
pnpm ui:build
```

## Architecture and Skills

### Orchestrator
Coordinates asynchronous execution across four specialized agents: **Search**, **Recommendation**, **Market**, and **Knowledge**.

### Property Search
A multi-turn conversational search engine that progressively refines results around each user's housing preferences.
- Extracts search criteria using regular expressions and natural language processing
- Maintains filter state across conversation turns using JSON
- Retrieves matching properties from an MLS database via MySQL Connector/Python
- Ranks results by relevance using cosine similarity

### Recommendation Engine
Delivers personalized recommendations based on the user's liked properties. A hybrid scoring model fuses structured feature similarity with embedding-based semantic similarity, and results are validated against comparable sold homes in the area.

### Retrieval-Augmented Generation (RAG)
Answers real estate questions using hybrid retrieval to ground responses in relevant context.

### Market Analysis
Aggregates regional market data over time, equipping OpenClaw to perform deeper trend analysis.

### Email
Drafts and sends emails on the user's behalf, protected by a human-in-the-loop guardrail that requires explicit approval before anything is sent.

### WhatsApp Formatting
Transforms property listings into clean, emoji-enhanced layouts optimized for mobile readability.
