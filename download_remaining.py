import json
import os
import time
from duckduckgo_search import DDGS
from curation.downloader import download_image_from_query
from curation.product_verifier import validate_product_for_search, ProductValidator

def sanitize_filename(name):
    import re
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    return name[:100]

def main():
    print("🚀 Iniciando descarga de imágenes para los productos faltantes...")
    
    if not os.path.exists("products_parsed.json"):
        print("❌ No se encontró products_parsed.json")
        return

    with open("products_parsed.json", "r", encoding="utf-8") as f:
        products = json.load(f)

    curation_status = {}
    if os.path.exists("curation_status.json"):
        with open("curation_status.json", "r", encoding="utf-8") as f:
            curation_status = json.load(f)

    # Identificar productos que NO tienen imagen o están rechazados/pendientes
    pending_products = []
    for p in products:
        sku = p['sku']
        status = curation_status.get(sku, {}).get('status', 'PENDING')
        filename = curation_status.get(sku, {}).get('filename', '')
        
        # Si no tiene imagen o la que tiene no es aceptable
        if status in ['PENDING', 'REJECTED', 'SKIP'] or not filename:
            # Validar si tiene datos suficientes antes de buscar
            validation = validate_product_for_search(p)
            if validation['is_valid']:
                pending_products.append(p)
            else:
                print(f"⏭️ SKU {sku} saltado: {validation['reason']}")

    print(f"📊 Items a buscar en DuckDuckGo: {len(pending_products)}")

    count = 0
    for product in pending_products:
        sku = product['sku']
        description = product['description']
        
        # Obtener query oficial según REGLA 7
        validator = ProductValidator(product)
        query = validator.get_search_query()
        
        print(f"\n🔍 [{count+1}/{len(pending_products)}] SKU {sku}: {description}")
        print(f"📡 Query: {query}")
        
        filename = f"{sku}_{sanitize_filename(description)}.jpg"
        filepath = os.path.join("banco_imagenes", filename)
        
        if download_image_from_query(query, filepath):
            print(f"✅ Descargada con éxito.")
            count += 1
        else:
            print(f"❌ No se pudo descargar imagen para {sku}")
        
        # Pequeña pausa para no ser bloqueados
        time.sleep(1.5)

    print(f"\n✅ Proceso terminado. Se descargaron {count} nuevas imágenes.")

if __name__ == "__main__":
    main()
