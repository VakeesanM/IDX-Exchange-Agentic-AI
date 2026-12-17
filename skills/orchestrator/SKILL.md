---
name: orchestrator
description: Orchestrates asynchronous multi-agent runs for real estate queries, including property searches, recommendations of similar properties, real estate knowledge questions, and market analysis. Only the coordinator agent may use this skill.
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# Real Estate Orchestrator

This skill lets the coordinator agent call up to four agents:

- Property Search Agent
- Property Recommendation Agent
- Knowledge Agent
- Market Analysis Agent

Multiple agents can be called at once. Their results are printed to the console. Use those results to write your response to the user.

## Step 1: Classify intents

Classify the user's query into one or more of these intents. A single query can contain several.

| Intent | Use when the user wants to... | Example |
|---|---|---|
| `search` | Find properties | "Find me a home in San Jose." |
| `recommend` | Find properties similar to one already found | "Show me more homes like the second one." |
| `knowledge` | Learn about real estate concepts or general information | "What does DOM (days on market) mean?" |
| `market` | Understand price trends or get market analysis for an area | "How have prices changed in San Jose?" |

`recommend` can only be used after a search has returned results. If the user asks for a search and recommendations in the same message, run `search` first, then `recommend` once there are results.

## Step 2: Write a prompt for each intent

For each intent, extract only the information relevant to it. Make each prompt self-contained: replace words like "there" or "that one" with the actual city or property.

## Step 3: Run the script

Pass intents and prompts as alternating pairs:

```bash
python3 "{baseDir}/scripts/main.py" '<intent1>' '<prompt1>' '<intent2>' '<prompt2>'
```

Add more pairs as needed. If a prompt contains an apostrophe, escape it as `'\''` (for example, `'What'\''s the price trend?'`).

### Example

**User:** "Find me a home in San Jose, and what's the price trend there for the past 5 months?"

Intent-prompt pairs:

- `search`: "Find me a home in San Jose"
- `market`: "What is the price trend in San Jose for the past 5 months?"

```bash
python3 "{baseDir}/scripts/main.py" 'search' 'Find me a home in San Jose' 'market' 'What is the price trend in San Jose for the past 5 months?'
```

## Handling the Property Search Agent

The Property Search Agent is multi-turn and remembers requirements from previous turns. It needs a city, a budget, and preferences before it can run a search.

Call it only through the orchestrator script with the `search` intent. The agent manages its own `new`, `update`, and `search` commands, so don't run them yourself.

### What to send

- **New search:** say that it's a new search and include the user's request.
- **Answer to a question:** say that it's an update to the current search, and include the question and the user's full answer in their own words. You don't need to resend earlier requirements.

This overrides Step 2 for search follow-ups: don't trim or summarize the user's answer.

### What you get back

**A question:** relay it to the user exactly as written, then wait for their answer. Questions come in this order, skipping city or budget if already known:

1. "What city do you want to search in?"
2. "What is your budget?"
3. "Do you have preferences like house type (condo, townhouse, single family), bedrooms, bathroom count, etc.?"

The preferences question is always asked, even if the user already gave some preferences.

**Results:** the agent returns two file locations:

- `{similar_loc}`: the closest matches. Read this file with `cat "<file_location>"` and present these listings to the user.
- `{listing_loc}`: all retrieved listings, for use by other skills.

### One search at a time

If the user wants different searches (such as two cities), finish the first before starting the next.

### Example

| Turn | User says | Prompt to send with `search` | Agent returns |
|---|---|---|---|
| 1 | "Find me a home with a pool." | New search: Find me a home with a pool. | City question |
| 2 | "San Jose." | Update to current search. Question: What city do you want to search in? Answer: San Jose. | Budget question |
| 3 | "My budget is 1000000." | Update to current search. Question: What is your budget? Answer: My budget is 1000000. | Preferences question |
| 4 | "A 3 bedroom condo with 2 baths and 1800 sqft." | Update to current search. Question: Do you have preferences? Answer: A 3 bedroom condo with 2 baths and 1800 sqft. | File locations |