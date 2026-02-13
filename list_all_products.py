"""
Script para listar todos los productos actuales
"""
import json

with open('products_parsed.json', 'r', encoding='utf-8') as f:
    productos = json.load(f)

print("="*80)
print(f"  LISTA COMPLETA DE PRODUCTOS ({len(productos)} total)")
print("="*80)

print("\nTODOS LOS PRODUCTOS:\n")
for i, p in enumerate(productos, 1):
    tag = p.get('tag', 'Sin categoría')
    print(f"{i:3d}. SKU: {p['sku']:15s} | {p['description'][:55]:55s} | {tag}")

print("\n" + "="*80)
print(f"Total: {len(productos)} productos")
print("="*80)

# Estadísticas
tags = {}
for p in productos:
    tag = p.get('tag', 'Sin categoría')
    tags[tag] = tags.get(tag, 0) + 1

print("\nPor categoría:")
for tag, count in sorted(tags.items(), key=lambda x: x[1], reverse=True):
    print(f"  {tag:30s} : {count:3d} productos")
