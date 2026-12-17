import json
import sys

path = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5

with open(path, "r", encoding="utf-8") as f:
    listing = json.load(f)


def format_listing(l: dict, number: int) -> str:
    return (
        f"*{number}.* 🏠 *{l.get('L_Address', 'Unknown address')}, {l.get('L_City', '')}*\n"
        f"💰 ${l.get('price')} | 🛏 {l.get('beds', '?')}bd/{l.get('baths', '?')}ba"
        f" | 📐 {l.get('sqft')} sqft\n"
        f"📅 {l.get('DaysOnMarket', '?')} days on market"
    )


def format_for_whatsapp(data, limit: int = 5) -> str:
    return '\n===========================\n'.join(
        format_listing(l, i) for i, l in enumerate(data[:limit], start=1)
    )


print(format_for_whatsapp(listing, limit))