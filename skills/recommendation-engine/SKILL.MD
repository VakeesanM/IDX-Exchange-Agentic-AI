---
name: recommendation-engine
description: Recommends properties similar to one the user already likes. Use after a property search when the user picks a listing and asks for more like it, e.g. "find me houses like number 4", "show me similar homes", or "I like the second one, what else is there?"
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# Recommendation Engine

Recommends properties similar to one the user likes.

## When to use

Run this skill only after the `property-search` skill has been run and the user has chosen a listing from its results. If there are no search results yet, run a property search first.

## How to use

1. Identify the listing the user chose.
2. Convert it to JSON using the field names below.
3. Run the script:

```bash
python3 {baseDir}/scripts/main.py '<liked_property_json>' "{baseDir}/skills/property-search/scripts/memory/all_listings.json"
```

The first argument is the liked property as a JSON string. The second is the path to all search results, which is always the path shown above.

If the JSON contains an apostrophe (for example, in a street name), replace it with `'\''` so the shell quoting stays intact.

## JSON fields

Always use these exact field names. Numeric values must be plain numbers, without `$`, commas, or units.

| Field | Meaning | Type |
|---|---|---|
| `L_Address` | Street address, including unit number | string |
| `L_City` | City | string |
| `L_SystemPrice` | Price | integer |
| `L_Keyword2` | Bedrooms | integer |
| `LM_Dec_3` | Bathrooms | decimal |
| `LM_Int2_3` | Living area in square feet | integer |
| `DaysOnMarket` | Days on market | integer |

## Example

Search results:

> **4.** 🏠 510 Saddle Brook Drive 122, San Jose
> 💰 $369000 | 🛏️ 3bd/2.0ba | 📐 1056 sqft
> 📅 7 days on market
>
> **5.** 🏠 5054 Cribari Vale, San Jose
> 💰 $459000 | 🛏️ 2bd/2.0ba | 📐 1240 sqft
> 📅 155 days on market

User: "Find me houses like number 4."

Command:

```bash
python3 {baseDir}/scripts/main.py '{"L_Address": "510 Saddle Brook Drive 122", "L_City": "San Jose", "L_SystemPrice": 369000, "L_Keyword2": 3, "LM_Dec_3": 2.0, "LM_Int2_3": 1056, "DaysOnMarket": 7}' "{baseDir}/skills/property-search/scripts/memory/all_listings.json"
```