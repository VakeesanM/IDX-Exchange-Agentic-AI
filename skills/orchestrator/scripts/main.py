import asyncio
import sys

# Prompt attached to each intent. {query} is replaced with the coordinator's query.
PROMPTS = {
    "search": "Use the Property-Search Skill. Find relevant results for the following request:\n{query}",
    "recommend": "Use the Recommendation Engine Skill. Give tailored recommendations for the following request:\n{query}",
    "analysis": "Use the Market Stats Skill. Provide a data-driven analysis for the following request:\n{query}",
    "knowledge": "Use the RAG skill. Answer the following question accurately and concisely:\n{query}",
}


async def run_agent(intent, query):
    prompt = PROMPTS[intent].format(query=query)

    # Each agent has the same name as its intent
    proc = await asyncio.create_subprocess_exec(
        "openclaw", "agent",
        "--agent", intent,
        "--message", prompt,
        stdout=asyncio.subprocess.PIPE,
    )
    stdout, _ = await proc.communicate()
    return f"[{intent}]\n{stdout.decode().strip()}"


async def main():
    args = sys.argv[1:]

   
    tasks = dict(zip(args[::2], args[1::2]))

    print(tasks)

    sys.exit()
    results = await asyncio.gather(
        *(run_agent(intent, query) for intent, query in tasks.items())
    )

    # Join outputs and return them to the coordinator via stdout
    print("\n\n".join(results))


if __name__ == "__main__":
    asyncio.run(main())