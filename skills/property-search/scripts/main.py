import sys
from memory import reset_memory, update_memormy, save_session, load_session
from parser import parse_property_query
from dataclasses import asdict
from database import search_active_listings
from similarity_search import find_similar_listings
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SESSION_FILE = BASE_DIR / "memory/"

memory = load_session()
action = sys.argv[1].lower()

if action == 'delete':
    memory = reset_memory(memory)
    save_session(memory)
    print("memory has been deleted")
    sys.exit()  


field = sys.argv[2].lower() if len(sys.argv) > 2 else ""
value = sys.argv[3].lower() if len(sys.argv) > 3 else ""

new_query = sys.argv[4] if len(sys.argv) > 4 else value
valid_params = False


if action == "new":
    memory = reset_memory(memory)
    parsed_text = parse_property_query(value)
    for key in parsed_text:
        if parsed_text[key] is not None:
            update_memormy(memory, key, parsed_text[key])
    update_memormy(memory, 'query', value)

if action == "update":
    if field == "city":
        update_memormy(memory, 'city', value)
    if field == 'budget':
        update_memormy(memory, 'maxPrice', value)
    if field == 'preference':
        preferences = parse_property_query(value)
        for key in preferences:
            if preferences[key] is not None:
                update_memormy(memory, key, preferences[key])
        update_memormy(memory, 'asked_perf', True)
    updated_query = memory.query + " "+ new_query
    update_memormy(memory, 'query', updated_query)
    
if memory.city is None:
    print("What city do you want to search in?")
elif memory.maxPrice is None:
    print("What is your budget?")
elif not memory.asked_perf:
    print("Do you have preferences like house types(Condo, townhouse, single family), bedrooms, bathroom counts, esc...?")
    update_memormy(memory, 'asked_perf', True)
else:
    valid_params = True

    
if valid_params:
    limit = sys.argv[2] if len(sys.argv) > 2 else 10
    k = sys.argv[3] if len(sys.argv) > 3 else 5

    listings = search_active_listings(memory, 1, limit)
    most_similar = find_similar_listings(memory.query, listings, k)

    listing_loc = SESSION_FILE + 'all_listings.json'
    similar_loc = SESSION_FILE + 'similar_res.json'

    memory.lastResults = listing_loc
    with open(listing_loc, 'w') as f:
        json.dump(asdict(listings), f, indent=2)
        print(f"All listings are saved at: {listing_loc}")
    with open(similar_loc, 'w') as f:
        json.dump(asdict(similar_loc), f, indent=2)
        print(f"All listings order by cosiane similarity are saved at: {similar_loc}")





save_session(memory)