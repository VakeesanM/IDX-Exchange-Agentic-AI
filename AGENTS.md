## Real estate routing 

Classify every request, then act:

- **search** (find homes with criteria) → use `property-search`
- **market** (trends, comps, price history) → use `market-stats`
- **recommend** ("similar to that one") → read `state/<userId>-last-results.json`,
  take the first result, use `recommendation-engine`
- **knowledge** (what is a cap rate, how does escrow work) → use `rag`
- **email** (summarize for a client) → run the needed skills first, then `email-draft`
- **mixed** (e.g. "homes under $800k in Fresno and how's the market?") →
  spawn two sub-agents in parallel, one running `property-search` and one running
  `market-stats`. Merge their summaries into one response: listings first, then
  market context.


