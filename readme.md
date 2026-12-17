# IDX Exchange Agentic AI

> A conversational, multi-agent real-estate assistant built as a collection of OpenClaw skills.

IDX Exchange turns natural-language housing requests into property searches, similarity-based recommendations, market statistics, grounded real-estate answers, and user-approved email drafts. The project combines structured MLS filtering with semantic embeddings, SQL analytics, hybrid retrieval, and explicit human approval for outbound email.

![IDX Exchange workflow](workflow_diagram.png)

## Why this project is interesting

Traditional property search usually makes users translate their preferences into rigid filters. IDX Exchange keeps the interaction conversational and lets an orchestrator route each request to the appropriate specialist.

For example, a user can ask:

> Find me a three-bedroom home in San Jose under $1.2M with a pool. What have prices done there recently? Also explain what days on market means.

The request can be decomposed into independent tasks:

- **Search active listings** using the user's location, budget, and preferences.
- **Analyze recent sold-property trends** for the requested city.
- **Retrieve supporting context** for the real-estate concept.
- **Present results** in a mobile-friendly format.

## Capabilities

- **Conversational property search** — Collects missing information across turns and preserves the current search state in JSON.
- **Structured MLS filtering** — Queries active listings in MySQL using city, maximum price, bedrooms, bathrooms, square footage, property type, pool, and view filters.
- **Semantic ranking** — Uses OpenAI `text-embedding-3-small` embeddings and cosine similarity to rank retrieved listings against the user's full request.
- **Hybrid recommendations** — Combines price, city, bedroom, square-footage, and embedding similarity signals to find homes similar to a selected listing.
- **Comparable-sales validation** — Compares recommended listings with recent sold properties in the same city and square-footage range.
- **Market analytics** — Reports monthly average prices, sales volume, average days on market, price changes, price per square foot, and list-to-close ratios.
- **Grounded real-estate answers** — Combines FAISS dense retrieval with BM25 sparse retrieval for questions about real-estate terms and concepts.
- **Human-in-the-loop email** — Creates an email draft and requires explicit user approval before sending it.
- **WhatsApp-ready output** — Formats listings with concise, emoji-enhanced fields for mobile messaging.

## Architecture

The project is organized as OpenClaw skills. The coordinator classifies a request, invokes one or more specialists, and combines their outputs into a response.

```text
User request
     |
     v
OpenClaw coordinator
     |
     +--> Property Search ------> MySQL active listings
     |                              |
     |                              +--> Embedding ranking
     |
     +--> Recommendation Engine -> Embeddings + sold comparables
     |
     +--> Market Stats ----------> MySQL sold-property analytics
     |
     +--> RAG -------------------> FAISS + BM25 retrieval
     |
     +--> Email -----------------> Draft -> explicit approval -> SMTP
     |
     +--> WhatsApp Formatting ----> Mobile-friendly listing text
```

### Orchestrator

`skills/orchestrator/` contains the coordinator skill and its asynchronous Python launcher. It maps intents to specialist agents:

| Intent | Specialist | Purpose |
| --- | --- | --- |
| `search` | Property Search | Find active listings from user requirements |
| `recommend` | Recommendation Engine | Find listings similar to a selected property |
| `analysis` | Market Stats | Analyze sold-property trends |
| `knowledge` | RAG | Retrieve context for grounded answers |

The orchestrator accepts alternating intent/prompt pairs, allowing multiple independent tasks to be dispatched from one user message.

### Property Search

`skills/property-search/` implements a stateful search flow:

1. Parse information already present in the user's message.
2. Ask for the city if it is missing.
3. Ask for the maximum budget if it is missing.
4. Ask for additional preferences.
5. Query active listings from the `rets_property` table.
6. Rank the retrieved listings using semantic similarity.
7. Save both the complete result set and the top matches as JSON.

The parser currently recognizes city, budget, bedrooms, bathrooms, square footage, property type, pool, and view requirements. Search state is stored under `skills/property-search/scripts/memory/`.

### Recommendation Engine

`skills/recommendation-engine/` accepts a liked property and a candidate-listing JSON file. It calculates a weighted score using:

- Price proximity
- Bedroom match
- City match
- Square-footage proximity
- Semantic embedding similarity

Each candidate is then validated against recent records in `california_sold`, using comparable square footage and a six-month time window. The output includes the similarity score and estimated comparable price information.

### Market Stats

`skills/market-stats/` provides two SQL-backed analyses:

- `price_trend` — Monthly sales count, average close price, average days on market, and month-over-month price change for a city.
- `general_market_summary` — City-level sales count, average close price, average price per square foot, average days on market, and list-to-close percentage.

### RAG

`skills/rag/` uses a hybrid retrieval pipeline:

- FAISS for dense vector retrieval
- BM25 for lexical retrieval
- An ensemble retriever to combine both signals

The indexed reference material lives in `skills/rag/scripts/documents/`, with the persisted FAISS index in `skills/rag/scripts/faiss_index/`.

### Email and WhatsApp formatting

The email skill separates drafting from sending. A draft must be shown to the user, and the exact draft must receive explicit approval before the SMTP script is called.

The WhatsApp formatter converts listing JSON into compact messages containing address, price, beds, baths, square footage, and days on market.

## Prerequisites

- Python 3.10 or newer
- Node.js and `pnpm` for OpenClaw
- MySQL with the IDX Exchange schema and listing data
- An OpenAI API key for embeddings and OpenClaw agents
- A Gmail account or SMTP-compatible account if email sending is enabled

## Installation

Clone both this repository and OpenClaw, then copy the skills into OpenClaw's skill directory:

```bash
git clone https://github.com/openclaw/openclaw.git
git clone https://github.com/VakeesanM/IDX-Exchange-Agentic-AI.git

cp -r IDX-Exchange-Agentic-AI/skills/. openclaw/skills/

cd IDX-Exchange-Agentic-AI
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python3 -m pip install -r requirements.txt

cd ../openclaw
pnpm install
pnpm build
pnpm ui:build
```

The OpenClaw installation and runtime configuration may change independently of this repository. Use the OpenClaw documentation for platform-specific runtime instructions.

## Environment variables

Create a `.env` file in the working directory used to run the Python skills:

```env
OPENAI_API_KEY=your_openai_api_key

MYSQL_HOST=localhost
MYSQL_USER=your_mysql_user
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=idx_exchange

EMAIL_ADDRESS=your_email@example.com
EMAIL_PASSWORD=your_smtp_or_app_password
```

Use an app password or another SMTP credential appropriate for the email provider. Never commit `.env`, API keys, database passwords, or email credentials.

## Running individual skills

The following commands can be run from the repository root.

### Start a new property search

```bash
python3 skills/property-search/scripts/main.py \
  new "Find me a three-bedroom condo in San Jose under $1.2m"
```

If required information is missing, the skill prints the next question. Add answers incrementally:

```bash
python3 skills/property-search/scripts/main.py update city "San Jose"
python3 skills/property-search/scripts/main.py update budget "1200000"
python3 skills/property-search/scripts/main.py update preference \
  "A three-bedroom condo with two baths and at least 1500 sqft"
```

Once the required fields are present, run the search:

```bash
python3 skills/property-search/scripts/main.py search 10 5
```

The command writes the complete results and semantically ranked results to the skill's memory directory. To clear the active search session:

```bash
python3 skills/property-search/scripts/main.py delete
```

### Run market analysis

```bash
# Monthly trend for the last 24 months by default
python3 skills/market-stats/scripts/cli.py price_trend "San Jose" 24

# Summary for the top 25 cities by default
python3 skills/market-stats/scripts/cli.py general_market_summary 25
```

### Run RAG retrieval

```bash
python3 skills/rag/scripts/cli.py "What does days on market mean?"
```

To rebuild the FAISS index after changing the source documents:

```bash
python3 skills/rag/scripts/create_vectorstore.py
```

### Format listings for WhatsApp

```bash
python3 skills/whatapps-formating/scripts/cli.py \
  skills/property-search/scripts/memory/similar_res.json 5
```

### Send email

The email workflow is intentionally two-step: show the draft first, then run the command only after explicit approval.

```bash
python3 skills/email/scripts/main.py \
  "Your property results" \
  "Here are the properties you requested."
```

## Data model expectations

The SQL scripts expect an `idx_exchange` database containing, at minimum:

- `rets_property` — Active listing records, including city, price, beds, baths, square footage, property type, and listing metadata.
- `california_sold` — Historical residential sales used for market statistics and comparable-property validation.

The exact column names are referenced directly in the SQL queries. If your IDX import uses a different schema, update the queries in `skills/property-search/scripts/database.py` and `skills/market-stats/scripts/trend_analysis.py` accordingly.

## Repository layout

```text
.
├── readme.md
├── requirements.txt
├── workflow_diagram.png
├── skills/
│   ├── orchestrator/           # Multi-agent routing
│   ├── property-search/        # Stateful SQL search + semantic ranking
│   ├── recommendation-engine/  # Similarity scoring + sold comparables
│   ├── market-stats/           # SQL-based market analytics
│   ├── rag/                    # FAISS + BM25 retrieval
│   ├── email/                  # Approved SMTP delivery
│   └── whatapps-formating/     # Mobile listing formatter
├── old_skills/                 # Earlier experimental implementations
└── weeks/                      # Development reports and project notes
```

## Engineering considerations

- **State isolation:** Search memory is local JSON state. A production deployment should use a durable, user-scoped store and define session expiration.
- **Credential safety:** Keep API, database, and SMTP credentials outside source control.
- **Embedding cost and latency:** Listing embeddings are generated during ranking. A production system should cache embeddings and invalidate them when listing data changes.
- **Database portability:** The current SQL targets the IDX Exchange MySQL schema and is not a generic MLS adapter.
- **Messaging safety:** Email delivery is an external side effect and must remain behind explicit approval.
- **Input validation:** Natural-language parsing is intentionally lightweight and should be expanded or replaced with structured extraction for broader production coverage.

## Project status

This repository is an internship-era prototype and engineering study project. It demonstrates the architecture and working components of a multi-agent real-estate assistant while leaving production concerns(authentication, durable session storage, observability, deployment, schema abstraction, and comprehensive automated tests)for future work.

