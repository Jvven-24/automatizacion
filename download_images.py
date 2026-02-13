import json
import os
import requests
import re
from duckduckgo_search import DDGS
import time

def sanitize_filename(name):
    # Shorten name if too long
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
            print(f"Failed with status {response.status_code}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")
    return False

def main():
    if not os.path.exists("banco_imagenes"):
        os.makedirs("banco_imagenes")

    with open("products_parsed.json", "r", encoding="utf-8") as f:
        products = json.load(f)

    # Process first 5
    products_to_process = products[:5]

    print(f"Starting download for {len(products_to_process)} items...")

    with DDGS() as ddgs:
        for product in products_to_process:
            sku = product['sku']
            query = product['search_query']
            print(f"Searching for: {query}")
            
            try:
                results = list(ddgs.images(
                    keywords=query,
                    max_results=1,
                    type_image='photo',
                ))
                
                if results:
                    image_url = results[0]['image']
                    print(f"Found image: {image_url}")
                    
                    filename = f"{sku}_{sanitize_filename(product['description'])}.jpg"
                    filepath = os.path.join("banco_imagenes", filename)
                    
                    if download_image(image_url, filepath):
                        print(f"Saved to {filepath}")
                    else:
                        print("Failed to download image.")
                else:
                    print("No images found.")
            
            except Exception as e:
                print(f"Search error: {e}")
            
            time.sleep(1)

if __name__ == "__main__":
    main()
