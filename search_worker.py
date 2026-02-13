import json
import os
import argparse
import time
import sys
# Añadir directorio actual al path para imports
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from curation.downloader import download_image_from_query
from curation.product_verifier import ProductValidator, validate_product_for_search

def sanitize_filename(name):
    import re
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    return name[:100]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunk", required=True, help="Archivo JSON con el trozo de productos")
    parser.add_argument("--id", required=True, help="ID del worker")
    args = parser.parse_args()

    worker_id = args.id
    print(f"\n==========================================")
    print(f"👷 WORKER #{worker_id} INICIADO")
    print(f"==========================================\n")

    if not os.path.exists(args.chunk):
        print(f"❌ No se encontró el archivo: {args.chunk}")
        return

    with open(args.chunk, 'r', encoding='utf-8') as f:
        products = json.load(f)

    print(f"📊 Procesando {len(products)} productos...")

    # Leer productos ya procesados para saltarlos
    if os.path.exists("curation_status.json"):
        try:
            with open("curation_status.json", "r", encoding="utf-8") as f:
                curation_status = json.load(f)
        except:
            pass
    else:
        curation_status = {}

    count = 0
    success_count = 0
    
    for product in products:
        sku = product['sku']
        description = product['description']
        count += 1
        
        # Verificar si ya tiene imagen OK (Evitar repetición)
        status_info = curation_status.get(sku, {})
        if status_info.get('status') in ['EXCELLENT', 'OK']:
            print(f"⏭️  [{count}/{len(products)}] SKU {sku} ya tiene imagen válida. Saltando.")
            continue
            
        # Validar si tiene datos suficientes antes de buscar
        validation = validate_product_for_search(product)
        if not validation['is_valid']:
            print(f"⚠️  [{count}/{len(products)}] SKU {sku} datos insuficientes: {validation['reason']}")
            continue

        # Generar Query Oficial (Regla 7)
        validator = ProductValidator(product)
        query = validator.get_search_query()
        
        print(f"\n🔍 [{count}/{len(products)}] SKU {sku}: {description}")
        print(f"📡 Query: {query}")
        
        filename = f"{sku}_{sanitize_filename(description)}.jpg"
        filepath = os.path.join("banco_imagenes", filename)
        
        # Intentar descarga estándar (DuckDuckGo)
        if download_image_from_query(query, filepath):
            print(f"✅ Descargada con éxito.")
            success_count += 1
        else:
            # Si falla la descarga estándar, podríamos intentar el modo screenshot si tuviéramos una URL de producto
            # Por ahora, dejamos la estructura lista para futuras extensiones
            print(f"❌ No se encontró imagen para {sku}")
        
        # Pausa para evitar bloqueos por IP
        time.sleep(2)

    print(f"\n==========================================")
    print(f"✅ WORKER #{worker_id} COMPLETADO")
    print(f"📊 Resumen: {success_count} imágenes nuevas.")
    print(f"==========================================\n")

if __name__ == "__main__":
    main()
