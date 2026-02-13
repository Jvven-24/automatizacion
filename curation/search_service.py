import os
import json
import time
import sys
import re

# Add current dir to path to find sibling modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from downloader import download_image_from_query
from smart_retry import get_better_query

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES_DIR = os.path.join(BASE_DIR, "banco_imagenes")
PRODUCTS_FILE = os.path.join(BASE_DIR, "products_parsed.json")
STATUS_FILE = os.path.join(BASE_DIR, "curation_status.json")

def sanitize(name): 
    return re.sub(r'[<>:"/\\|?*]', '_', name)[:100]

def load_products():
    if os.path.exists(PRODUCTS_FILE):
        with open(PRODUCTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def load_curation_status():
    if os.path.exists(STATUS_FILE):
        try:
            # Usar un pequeño delay o bloqueo si es posible (lectura simple)
            with open(STATUS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
             return {}
    return {}

def main():
    print("Starting Search Service...")
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)

    products = load_products()
    print(f"Loaded {len(products)} products.")

    while True:
        try:
            status_map = load_curation_status()
            pending_count = 0
            
            # Listar archivos una vez por ciclo para rapidez
            banco_files = os.listdir(IMAGES_DIR)
            
            for i, product in enumerate(products):
                sku = product['sku']
                
                # Check if we have an image in banco_imagenes
                has_image = any(f.startswith(f"{sku}_") for f in banco_files)
                
                if has_image:
                    continue
                
                # IMPORTANTE: Si ya está en el mapa de curación, NO descargar.
                # El Curator se encarga de los retries si son WARNING/REJECTED.
                # El Search Service SOLO descarga por primera vez.
                if sku in status_map:
                    continue
                
                # Download NEW image
                print(f"[{i+1}/{len(products)}] Downloading new: {sku}")
                
                # Attempt 0 (Default)
                query = get_better_query(product, 0)
                filename = f"{sku}_{sanitize(product['description'])}.jpg"
                filepath = os.path.join(IMAGES_DIR, filename)
                
                success = download_image_from_query(query, filepath)
                if success:
                    print(f" -> OK: {filename}")
                else:
                    print(" -> FAILED")
                
                pending_count += 1
                time.sleep(1.5) # Rate limit
                
                # Reload status
                status_map = load_curation_status()

            if pending_count == 0:
                print("No pending items. Sleeping 10s...")
                time.sleep(10)
            else:
                print("Batch finished. Sleeping 5s...")
                time.sleep(5)

        except Exception as e:
            print(f"Error in search loop: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
