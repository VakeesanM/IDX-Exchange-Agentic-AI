import json
import sys


path = sys.argv[1]

with open(path, "r", encoding="utf-8") as f:
    listing = json.load(f)


def format_listing(l: dict) -> str:
    return (
        f"🏠 *{l.get('L_Address', 'Unknown address')}, {l.get('L_City', '')}*\n"
        f"💰 ${(l.get('price'))} | 🛏 {l.get('beds', '?')}bd/{l.get('baths', '?')}ba"
        f" | 📐 {(l.get('sqft'))} sqft\n"
        f"📅 {l.get('DaysOnMarket', '?')} days on market"
    )

def format_for_whatsapp(data, limit: int = 5) -> str:
    limit = min(limit, len(data))
    output = '\n===========================\n'.join([format_listing(data[i]) for i in range(limit)])
    return output

print(format_for_whatsapp(listing))