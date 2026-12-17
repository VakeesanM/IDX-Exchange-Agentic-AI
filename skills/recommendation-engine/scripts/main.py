"""
Recommend the listings most similar to one the user likes.

Usage:
    python recommend.py '<liked property JSON or path to it>' candidates.json
"""
import argparse
import asyncio
import json
import os
import sys

import numpy as np
from dotenv import load_dotenv
from openai import AsyncOpenAI
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import create_engine, text

load_dotenv()

USER = os.getenv("MYSQL_USER")
PASSWORD = os.getenv("MYSQL_PASSWORD")
IP = os.getenv("MYSQL_IP")
DATABASE = os.getenv("MYSQL_DATABASE")
engine = create_engine(f"mysql+mysqlconnector://{USER}:{PASSWORD}@{IP}/{DATABASE}")

client = AsyncOpenAI()
MAX_CONCURRENCY = 10
_sem = asyncio.Semaphore(MAX_CONCURRENCY)

NUMERIC_FIELDS = ("L_SystemPrice", "LM_Int2_3")


def clean_listing(row: dict) -> dict | None:
    """Convert price and sqft to numbers. Return None if the row is unusable."""
    try:
        cleaned = dict(row)
        for field in NUMERIC_FIELDS:
            cleaned[field] = float(cleaned[field])
            if cleaned[field] <= 0:
                return None
        return cleaned if cleaned.get("L_City") else None
    except (KeyError, TypeError, ValueError):
        return None


async def get_embedding(content: str, model: str = "text-embedding-3-small") -> list[float]:
    content = content.replace("\n", " ").strip()[:8000]
    async with _sem:
        response = await client.embeddings.create(model=model, input=content)
    return response.data[0].embedding


async def build_listing_embedding(row: dict) -> list[float]:
    description = f"""Home in {row["L_City"]}, CA.
        {row.get("L_Keyword2", "?")} beds, {row.get("LM_Dec_3", "?")} baths.
        {row["LM_Int2_3"]:,.0f} sq ft.
        Price: ${row["L_SystemPrice"]:,.0f}.
        {row.get("L_Remarks") or ""}
        """
    return await get_embedding(description)


async def build_all_listing_embeddings(listings: list[dict]) -> list[list[float]]:
    return await asyncio.gather(*(build_listing_embedding(row) for row in listings))


def calculate_similarity_score(target: dict, candidate: dict,
                               target_emb: list[float], candidate_emb: list[float]) -> float:
    score = 0.0

    price_diff = abs(target["L_SystemPrice"] - candidate["L_SystemPrice"])
    if price_diff < 50_000: score += 20
    elif price_diff < 150_000: score += 12
    elif price_diff < 300_000: score += 5

    beds = target.get("L_Keyword2")
    if beds is not None and str(beds) == str(candidate.get("L_Keyword2")): score += 15
    if target["L_City"].strip().lower() == candidate["L_City"].strip().lower(): score += 15

    sqft_diff = abs(target["LM_Int2_3"] - candidate["LM_Int2_3"])
    if sqft_diff < 300: score += 10
    elif sqft_diff < 700: score += 5

    sem_sim = cosine_similarity(
        np.array(target_emb).reshape(1, -1),
        np.array(candidate_emb).reshape(1, -1),
    )[0][0]
    score += float(sem_sim) * 40
    return round(score, 2)


def rank_candidates(target, candidates, target_emb, candidate_embs) -> list[tuple[float, dict]]:
    """Score every candidate against the liked property, best first."""
    scored = [
        (calculate_similarity_score(target, cand, target_emb, emb), cand)
        for cand, emb in zip(candidates, candidate_embs)
    ]
    return sorted(scored, key=lambda pair: pair[0], reverse=True)


def validate_with_comps(city: str, sqft: float, price: float) -> dict:
    sql = text("""
        SELECT
            AVG(ClosePrice / LivingArea) AS avg_ppsf,
            COUNT(*) AS comp_count
        FROM california_sold
        WHERE City = :city
          AND PropertyType = 'Residential'
          AND LivingArea BETWEEN :lower_bound AND :upper_bound
          AND LivingArea > 0
          AND ClosePrice > 0
          AND CloseDate >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
    """)

    with engine.connect() as conn:
        row = conn.execute(sql, {
            "city": city,
            "lower_bound": int(sqft * 0.8),
            "upper_bound": int(sqft * 1.2),
        }).mappings().first()

    comp_count = row["comp_count"] or 0
    avg_ppsf = float(row["avg_ppsf"]) if row["avg_ppsf"] is not None else None

    if not comp_count or avg_ppsf is None:
        return {"comp_price": None, "list_price": price, "comp_count": 0, "delta_pct": None}

    comp_price = avg_ppsf * sqft
    return {
        "comp_price": round(comp_price),
        "list_price": price,
        "comp_count": comp_count,
        "delta_pct": round((price - comp_price) / comp_price * 100, 1),
    }


def recommend(liked: dict, listings: list[dict], k: int = 5) -> list[dict]:
    """Return up to k listings, most similar first, that have recent comps."""
    target = clean_listing(liked)
    if target is None:
        raise ValueError("Liked property needs L_City, L_SystemPrice and LM_Int2_3")

    candidates = []
    seen_ids = {str(target.get("L_ID"))} if target.get("L_ID") is not None else set()
    for row in map(clean_listing, listings):
        if row is None:
            continue
        listing_id = row.get("L_ID")
        if listing_id is not None:
            if str(listing_id) in seen_ids:  # the liked home itself, or a duplicate
                continue
            seen_ids.add(str(listing_id))
        candidates.append(row)

    if not candidates:
        return []

    embeddings = asyncio.run(build_all_listing_embeddings([target] + candidates))
    ranked = rank_candidates(target, candidates, embeddings[0], embeddings[1:])

    results = []
    for score, cand in ranked:
        comps = validate_with_comps(cand["L_City"], cand["LM_Int2_3"], cand["L_SystemPrice"])
        if comps["comp_price"] is None:
            continue
        results.append({"similarity_score": score, "comps": comps, "listing": cand})
        if len(results) == k:
            break
    return results


def load_json(value: str):
    """Accept either a JSON string or a path to a JSON file."""
    if value.lstrip().startswith(("{", "[")):
        return json.loads(value)
    with open(value, encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recommend similar properties.")
    parser.add_argument("liked", help="JSON of the liked property (or a path to it)")
    parser.add_argument("listings", help="Path to a JSON array of candidate properties")
    args = parser.parse_args()

    try:
        liked = load_json(args.liked)
        listings = load_json(args.listings)
        if not isinstance(liked, dict) or not isinstance(listings, list):
            raise ValueError("Expected one object for liked and an array for listings")
        results = recommend(liked, listings)
    except (OSError, ValueError) as e:
        sys.exit(f"Error: {e}")

    if len(results) < 5:
        print(f"Only {len(results)} valid matches found.", file=sys.stderr)
    print(json.dumps(results, indent=2, default=str))


main()