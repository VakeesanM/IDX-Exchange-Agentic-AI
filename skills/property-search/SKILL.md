---
name: property-search
description: A multi-turn property search that refines search parameters by asking the user about their requirements, then returns real estate listings that match. Always use this skill when the user is trying to find property.
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# Overview

A multi-turn property search skill with memory. It refines the user's query by asking questions, remembers the requirements from previous turns, and saves relevant real estate listings to JSON files.

Three pieces of information are required before a search can run:

1. City
2. Budget
3. Preferences

If any are missing, the skill outputs the question you should ask the user to get it.

# When to use

Use this skill whenever the user wants to find real estate listings based on their requirements.

# How to use

## 1. Start a new search

When the user first starts a search, run:

```bash
python3 {baseDir}/scripts/main.py "new" "<User's query>"
```

This extracts the search information already present in the query.

## 2. Ask the questions the skill outputs

The skill asks for missing information in this priority order: city, then budget, then preferences. It outputs one of the following questions:

| Missing information | Question output by the skill |
|---|---|
| City | "What city do you want to search in?" |
| Budget (max price) | "What is your budget?" |
| Preferences | "Do you have preferences like house type (condo, townhouse, single family), bedrooms, bathroom count, etc.?" |

The preferences question is always asked, even if the query already included some preferences, because more detail improves the results.

When the skill outputs a question, relay that exact question to the user and wait for their response.

## 3. Update the search with the user's answers

**City or budget:**

```bash
python3 {baseDir}/scripts/main.py "update" "<field>" "<value>" "<User's query>"
```

- `<field>` is either `city` or `budget`.
- `<value>` is the city name or the budget amount.

**Preferences:**

```bash
python3 {baseDir}/scripts/main.py "update" "preference" "<User's query>"
```

For preferences, pass the user's entire query as the value. The skill extracts the details itself.

## 4. Run the search

Once city, budget, and preferences are all filled in, run:

```bash
python3 {baseDir}/scripts/main.py "search" "<limit>" "<top_k>"
```

- `limit`: the number of listings retrieved from the SQL database (default: 10).
- `top_k`: the number of most similar listings kept, ranked by cosine similarity (default: 5).

**Important:** provide either both `limit` and `top_k`, or neither. Providing only one will break the script. To use the defaults, run:

```bash
python3 {baseDir}/scripts/main.py "search"
```

## 5. Delete an existing search

```bash
python3 {baseDir}/scripts/main.py "delete" "<limit>" "<top_k>"
```

# Search output

The search outputs two file locations:

- `{listing_loc}`: all retrieved listings (used by other skills).
- `{similar_loc}`: the top listings ordered by cosine similarity.

Open either file with `cat "<file_location>"`. For direct answers to the user's search, use `{similar_loc}`.

# Example

## Turn 1

**User:** Find me a home with a pool.

- Run: `python3 {baseDir}/scripts/main.py "new" "Find me a home with a pool."`
- Skill outputs: "What city do you want to search in?"

**AI:** What city do you want to search in?

## Turn 2

**User:** Find me a home in San Jose.

- Run: `python3 {baseDir}/scripts/main.py "update" "city" "San Jose" "Find me a home in San Jose."`
- Skill outputs: "What is your budget?"

**AI:** What is your budget?

## Turn 3

**User:** My budget is 1000000.

- Run: `python3 {baseDir}/scripts/main.py "update" "budget" "1000000" "My budget is 1000000."`
- Skill outputs: "Do you have preferences like house type (condo, townhouse, single family), bedrooms, bathroom count, etc.?"

**AI:** Do you have preferences like house type (condo, townhouse, single family), bedrooms, bathroom count, etc.?

## Turn 4

**User:** My preferences are a 3 bedroom condo with 2 baths and 1800 sqft.

- Run: `python3 {baseDir}/scripts/main.py "update" "preference" "My preferences are a 3 bedroom condo with 2 baths and 1800 sqft."`
- City, budget, and preferences are now filled in, so run: `python3 {baseDir}/scripts/main.py "search"`
- Skill outputs:
  - All listings are saved at: `{listing_loc}`
  - All listings ordered by cosine similarity are saved at: `{similar_loc}`

**AI:** Read `{similar_loc}` and present the matching listings to the user.