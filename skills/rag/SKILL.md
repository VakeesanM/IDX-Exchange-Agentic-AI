---
name: rag
description: Provides context for answering questions about real estate terms and facts, and supplies a general market summary. Use when the user asks about real estate terminology, concepts, or facts, or wants a market overview.
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# RAG

Provides information about real estate terms and facts.

The purpose of this skill is to retrieve the context needed to answer the user's query. Use the returned context to generate an answer that is grounded in it.

## When to Use

Use this skill when the user asks a question about real estate terminology, facts, etc. The skill also provides a general market summary, which can be used to answer broader market questions.

## How to Run

This skill has two main functions: `RAG` and `general_market_summary`.

### RAG

To retrieve context for a user's question, run:

```bash
python3 {baseDir}/scripts/cli.py "<User Query>"
```

This returns the context needed to answer the user's question.

### General Market Summary

If you need a general market summary, run this instead:

```bash
cat {baseDir}/scripts/documents/market_summary.txt
```