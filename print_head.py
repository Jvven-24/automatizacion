import json

with open("products_parsed.json", "r", encoding="utf-8") as f:
    products = json.load(f)

for p in products[:3]:
    print(p['search_query'])
