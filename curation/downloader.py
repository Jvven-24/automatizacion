import requests
import os
import time
from duckduckgo_search import DDGS

from .browser_scraper import run_screenshot

def download_image_from_query(query, filepath):
    """
    Busca una imagen usando DDG y la descarga.
    Si el dominio es difícil, usa el modo screenshot.
    """
    print(f"📡 Buscando imágenes para: {query}")
    
    # Dominios que requieren screenshot (Regla del usuario)
    DIFFICULT_DOMAINS = [
        'corripio.com.do', 'casacuesta.com.do', 'amazon.com', 
        'walmart.com', 'ikea.com', 'jumbo.com.do'
    ]
    
    try:
        with DDGS() as ddgs:
            # Obtener hasta 5 candidatos para tener más opciones
            results = list(ddgs.images(
                keywords=query,
                max_results=5,
                type_image='photo',
            ))
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            for res in results:
                image_url = res['image']
                source_url = res.get('url', '')
                
                # REGLA: Si la página de origen es difícil, intentar screenshot de la página directamente
                if any(domain in source_url.lower() for domain in DIFFICULT_DOMAINS):
                    print(f"🕵️  Sitio difícil detectado: {source_url}. Usando modo Screenshot...")
                    if run_screenshot(source_url, filepath):
                        return True
                    continue # Si falla el screenshot, intentar con la siguiente imagen

                try:
                    # Intento de descarga directa normal
                    response = requests.get(image_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        content_type = response.headers.get('Content-Type', '')
                        if 'image' not in content_type and 'application/octet-stream' not in content_type:
                            continue

                        with open(filepath, 'wb') as f:
                            f.write(response.content)
                        return True
                except Exception as e:
                    print(f"⚠️  Error descargando {image_url}: {e}")
                    
    except Exception as e:
        print(f"❌ Error en API de búsqueda: {e}")
        
    return False
