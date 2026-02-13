import json

# Leer log
with open('web_extraction_log.json', encoding='utf-8') as f:
    log = json.load(f)

print(f"✅ Total de imágenes extraídas: {len(log)}")

# Agrupar por URL
urls = {}
for entry in log:
    url = entry['source_url']
    domain = url.split('/')[2]
    urls[domain] = urls.get(domain, 0) + 1

print("\n📊 Imágenes por tienda:")
for domain, count in sorted(urls.items(), key=lambda x: x[1], reverse=True):
    print(f"  • {domain}: {count} imágenes")

# Top productos
print(f"\n🏆 Top 10 mejores matches:")
top = sorted(log, key=lambda x: x['match_score'], reverse=True)[:10]
for i, p in enumerate(top, 1):
    print(f"  {i}. SKU {p['sku']}: {p['description'][:50]}... (Score: {p['match_score']:.1f})")

# Productos únicos
skus = set(e['sku'] for e in log)
print(f"\n📦 Productos únicos encontrados: {len(skus)}")
