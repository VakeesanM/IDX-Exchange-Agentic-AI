import re
from typing import Optional, TypedDict


class PropertyQuery(TypedDict):
    city: Optional[str]
    maxPrice: Optional[float]
    beds: Optional[int]
    baths: Optional[float]
    sqft: Optional[int]
    type: Optional[str]
    pool: Optional[str]
    hasView: Optional[str]


TYPE_MAP = {
    "condo": "Condominium",
    "townhome": "Townhouse",
    "single family": "SingleFamilyResidence",
    "land": "UnimprovedLand",
}


def parse_property_query(query: str) -> PropertyQuery:
    city_match = re.search(r"in ([A-Za-z\s]+?)(?:\s+under|\s+with|\s+at|$)", query, re.I)
    price_match = re.search(r"under \$?([\d,.]+)(k|m)?", query, re.I)
    beds_match = re.search(r"(\d+)[\s-]*(bed|beds|bedroom|bedrooms)", query, re.I)
    baths_match = re.search(r"(\d+(?:\.5)?)[\s-]*(bath|baths|bathroom)", query, re.I)
    sqft_match = re.search(r"(\d+)[\s,]*(sqft|sq ft|square feet)", query, re.I)
    pool_match = re.search(r"pool", query, re.I) is not None
    view_match = re.search(r"view", query, re.I) is not None

    lowered = query.lower()
    type_key = next((k for k in TYPE_MAP if k in lowered), None)

    max_price = None
    if price_match:
        max_price = float(price_match.group(1).replace(",", ""))
        suffix = (price_match.group(2) or "").lower()
        if suffix == "k":
            max_price *= 1_000
        elif suffix == "m":
            max_price *= 1_000_000

    city = city_match.group(1).strip() if city_match else None

    return {
        "city": city or None,
        "maxPrice": max_price,
        "beds": int(beds_match.group(1)) if beds_match else None,
        "baths": float(baths_match.group(1)) if baths_match else None,
        "sqft": int(sqft_match.group(1)) if sqft_match else None,
        "type": TYPE_MAP[type_key] if type_key else None,
        "pool": "True" if pool_match else None,
        "hasView": "True" if view_match else None,
    }

if __name__ == "__main__":
    res = parse_property_query("Three Bedroom house in Manteca with 1000 sqft")

    for field in res:
        if res[field] is not None:
            print(res[field])
