import json
import os
import requests
import re
from duckduckgo_search import DDGS
import time

def sanitize_filename(name):
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    return name[:100]

def download_image(url, filepath):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return True
        else:
            print(f"Failed {url}: Status {response.status_code}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")
    return False

def main():
    if not os.path.exists("banco_imagenes"):
        os.makedirs("banco_imagenes")

    with open("products_parsed.json", "r", encoding="utf-8") as f:
        products = json.load(f)

    print(f"Starting image bank generation for {len(products)} products.")
    
    # Track success
    success_count = 0
    fail_count = 0

    with DDGS() as ddgs:
        for i, product in enumerate(products):
            sku = product['sku']
            description = product['description']
            query = product['search_query']
            
            # Check if already exists
            filename_base = f"{sku}_{sanitize_filename(description)}"
            filepath = os.path.join("banco_imagenes", f"{filename_base}.jpg")
            
            if os.path.exists(filepath):
                print(f"[{i+1}/{len(products)}] already exists: {sku}")
                success_count += 1
                continue

            print(f"[{i+1}/{len(products)}] Searching: {sku} - {description[:30]}...")
            
            image_saved = False
            try:
                # Try to find up to 3 images
                results = list(ddgs.images(
                    keywords=query,
                    max_results=3,
                    type_image='photo',
                ))
                
                for res in results:
                    image_url = res['image']
                    if download_image(image_url, filepath):
                        print(f"  -> Saved image.")
                        image_saved = True
                        break # Stop if successful
                    else:
                        print(f"  -> Failed to download match, trying next...")
                
                if image_saved:
                    success_count += 1
                else:
                    print("  -> No usable images found or all downloads failed.")
                    fail_count += 1

            except Exception as e:
                print(f"  -> Search error: {e}")
                time.sleep(2) # Backoff
            
            time.sleep(1) # Polite delay

    print(f"\nCompleted. Success: {success_count}, Failed: {fail_count}")

if __name__ == "__main__":
    main()
