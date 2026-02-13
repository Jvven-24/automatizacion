"""
Sistema de extracción ASÍNCRONA de imágenes desde catálogos web
Procesamiento en tiempo real con actualizaciones incrementales
"""
import os
import json
import re
import asyncio
import aiohttp
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from PIL import Image
from io import BytesIO
from datetime import datetime
from difflib import SequenceMatcher
import time
from concurrent.futures import ThreadPoolExecutor

class AsyncWebCatalogScraper:
    """Extractor asíncrono de imágenes desde catálogos web"""
    
    def __init__(self, products_file, images_dir):
        self.products_file = products_file
        self.images_dir = images_dir
        self.products = self.load_products()
        self.extraction_log = []
        self.matches_found = 0
        self.images_processed = 0
        
        # Headers para simular navegador
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Crear directorio para imágenes web
        self.web_extracted_dir = os.path.join(os.path.dirname(images_dir), "web_extracted")
        if not os.path.exists(self.web_extracted_dir):
            os.makedirs(self.web_extracted_dir)
        
        # Archivo de log incremental
        self.log_file = os.path.join(os.path.dirname(images_dir), "web_extraction_log.json")
    
    def load_products(self):
        """Carga la lista de productos"""
        with open(self.products_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def sanitize_filename(self, name):
        """Sanitiza nombres de archivo"""
        name = re.sub(r'[<>:"/\\|?*]', '_', name)
        return name[:100]
    
    def similarity_score(self, text1, text2):
        """Calcula similitud entre dos textos"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def save_log_incremental(self):
        """Guarda el log de forma incremental"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(self.extraction_log, f, indent=2, ensure_ascii=False)
    
    async def download_image_async(self, session, url):
        """Descarga una imagen de forma asíncrona"""
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=15)) as response:
                if response.status != 200:
                    return None
                
                # Verificar que es una imagen
                content_type = response.headers.get('content-type', '')
                if 'image' not in content_type.lower():
                    return None
                
                # Leer contenido
                content = await response.read()
                
                # Convertir a PIL Image en thread pool (operación bloqueante)
                loop = asyncio.get_event_loop()
                image = await loop.run_in_executor(
                    None, 
                    lambda: Image.open(BytesIO(content))
                )
                
                # Filtrar imágenes muy pequeñas
                if image.width < 200 or image.height < 200:
                    return None
                
                return image
                
        except Exception as e:
            return None
    
    async def extract_images_from_url_async(self, session, url, url_index, total_urls):
        """Extrae todas las imágenes de una URL de forma asíncrona"""
        print(f"\n{'='*70}")
        print(f"[{url_index}/{total_urls}] 🌐 Procesando: {url}")
        print(f"{'='*70}")
        
        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as response:
                if response.status != 200:
                    print(f"  ❌ Error: HTTP {response.status}")
                    return []
                
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                # Extraer texto de la página
                page_text = soup.get_text()
                
                # Encontrar todas las imágenes
                images = []
                img_tags = soup.find_all('img')
                
                print(f"  📸 Encontradas {len(img_tags)} etiquetas <img>")
                
                for img_tag in img_tags:
                    img_url = img_tag.get('src') or img_tag.get('data-src') or img_tag.get('data-lazy-src')
                    
                    if not img_url:
                        continue
                    
                    # Convertir a URL absoluta
                    img_url = urljoin(url, img_url)
                    
                    # Filtrar URLs no válidas
                    if not img_url.startswith(('http://', 'https://')):
                        continue
                    
                    # Extraer alt text y contexto
                    alt_text = img_tag.get('alt', '')
                    title = img_tag.get('title', '')
                    
                    # Buscar texto cercano
                    parent_text = ''
                    if img_tag.parent:
                        parent_text = img_tag.parent.get_text(strip=True)
                    
                    images.append({
                        'url': img_url,
                        'alt': alt_text,
                        'title': title,
                        'context': parent_text,
                        'page_text': page_text,
                        'source_url': url
                    })
                
                print(f"  ✅ {len(images)} URLs de imágenes válidas")
                return images
                
        except Exception as e:
            print(f"  ❌ Error procesando URL: {e}")
            return []
    
    def find_matching_product(self, image_data):
        """Encuentra el producto que mejor coincide con la imagen"""
        best_match = None
        best_score = 0
        
        # Combinar todo el texto disponible
        combined_text = f"{image_data['alt']} {image_data['title']} {image_data['context']} {image_data['page_text']}"
        
        for product in self.products:
            sku = product['sku']
            description = product['description']
            
            # Buscar SKU exacto
            sku_in_text = sku.lower() in combined_text.lower()
            
            # Extraer palabras clave de la descripción
            keywords = description.lower().split()
            keyword_matches = sum(1 for kw in keywords if len(kw) > 3 and kw in combined_text.lower())
            
            # Similitud con alt text
            alt_similarity = self.similarity_score(description, image_data['alt'])
            
            # Similitud con contexto
            context_similarity = self.similarity_score(description, image_data['context'])
            
            # Score combinado
            score = 0
            if sku_in_text:
                score += 60
            score += keyword_matches * 8
            score += alt_similarity * 25
            score += context_similarity * 15
            
            if score > best_score and score > 25:
                best_score = score
                best_match = product
        
        return best_match, best_score
    
    def save_extracted_image(self, image, image_data, product, score):
        """Guarda la imagen extraída"""
        sku = product['sku']
        description = product['description']
        
        # Nombre del archivo
        filename = f"{sku}_{self.sanitize_filename(description)}.jpg"
        filepath = os.path.join(self.images_dir, filename)
        
        # Guardar también en web_extracted
        url_hash = abs(hash(image_data['url'])) % 10000
        extracted_filename = f"{sku}_web_{url_hash}.jpg"
        extracted_filepath = os.path.join(self.web_extracted_dir, extracted_filename)
        
        # Convertir a RGB
        if image.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Guardar imagen
        image.save(filepath, 'JPEG', quality=95)
        image.save(extracted_filepath, 'JPEG', quality=95)
        
        return filepath, extracted_filepath
    
    async def process_image_async(self, session, img_data, url_index, total_urls):
        """Procesa una imagen de forma asíncrona"""
        self.images_processed += 1
        
        # Descargar imagen
        image = await self.download_image_async(session, img_data['url'])
        
        if image is None:
            return None
        
        # Hacer matching (operación rápida, no necesita async)
        product, score = self.find_matching_product(img_data)
        
        if product and score >= 30:
            self.matches_found += 1
            
            # Guardar imagen (operación bloqueante, usar thread pool)
            loop = asyncio.get_event_loop()
            filepath, extracted_filepath = await loop.run_in_executor(
                None,
                lambda: self.save_extracted_image(image, img_data, product, score)
            )
            
            # Log entry
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'source_url': img_data['source_url'],
                'image_url': img_data['url'],
                'sku': product['sku'],
                'description': product['description'],
                'match_score': round(score, 2),
                'image_path': filepath,
                'extracted_path': extracted_filepath,
                'alt_text': img_data['alt'],
                'title': img_data['title']
            }
            
            self.extraction_log.append(log_entry)
            
            # Guardar log incremental
            await loop.run_in_executor(None, self.save_log_incremental)
            
            # Mostrar en tiempo real
            print(f"\n  ✅ MATCH #{self.matches_found}! SKU {product['sku']} (Score: {score:.1f})")
            print(f"     📦 {product['description'][:55]}...")
            print(f"     💾 {os.path.basename(filepath)}")
            print(f"     🌐 Fuente: {img_data['source_url'].split('/')[2]}")
            
            return log_entry
        
        return None
    
    async def scrape_url_async(self, session, url, url_index, total_urls):
        """Scrape una URL de forma asíncrona"""
        # Extraer imágenes
        images_data = await self.extract_images_from_url_async(session, url, url_index, total_urls)
        
        if not images_data:
            print(f"  ⚠️  No se encontraron imágenes válidas")
            return 0
        
        print(f"\n  🔍 Procesando {len(images_data)} imágenes en paralelo...")
        print(f"  {'─'*68}")
        
        # Procesar todas las imágenes en paralelo
        tasks = [
            self.process_image_async(session, img_data, url_index, total_urls)
            for img_data in images_data
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Contar matches exitosos
        matches = sum(1 for r in results if r is not None and not isinstance(r, Exception))
        
        print(f"\n  📊 Resultados de {url.split('/')[2]}:")
        print(f"     • Imágenes procesadas: {len(images_data)}")
        print(f"     • Matches encontrados: {matches}")
        print(f"     • Total acumulado: {self.matches_found} matches")
        
        return matches
    
    async def scrape_multiple_urls_async(self, urls, min_match_score=30):
        """Scrape múltiples URLs de forma asíncrona"""
        print("\n" + "="*70)
        print("🌐 EXTRACTOR ASÍNCRONO DE IMÁGENES DESDE CATÁLOGOS WEB")
        print("="*70)
        print(f"📋 URLs a procesar: {len(urls)}")
        print(f"🎯 Score mínimo de match: {min_match_score}")
        print(f"⚡ Modo: Procesamiento asíncrono en tiempo real")
        print("="*70)
        
        start_time = time.time()
        
        # Crear sesión HTTP asíncrona
        timeout = aiohttp.ClientTimeout(total=30)
        connector = aiohttp.TCPConnector(limit=10)  # Máximo 10 conexiones simultáneas
        
        async with aiohttp.ClientSession(
            headers=self.headers,
            timeout=timeout,
            connector=connector
        ) as session:
            
            # Procesar URLs secuencialmente (para no sobrecargar servidores)
            for i, url in enumerate(urls, 1):
                await self.scrape_url_async(session, url, i, len(urls))
                
                # Pausa entre URLs
                if i < len(urls):
                    print(f"\n  ⏸️  Pausa de 2 segundos antes de la siguiente URL...")
                    await asyncio.sleep(2)
        
        elapsed_time = time.time() - start_time
        
        # Resumen final
        print("\n" + "="*70)
        print("📊 RESUMEN FINAL DE EXTRACCIÓN")
        print("="*70)
        print(f"🌐 URLs procesadas: {len(urls)}")
        print(f"📸 Imágenes procesadas: {self.images_processed}")
        print(f"✅ Matches encontrados: {self.matches_found}")
        print(f"⏱️  Tiempo total: {elapsed_time:.1f} segundos")
        print(f"📁 Imágenes guardadas en: {self.images_dir}")
        print(f"📁 Copias de referencia en: {self.web_extracted_dir}")
        print(f"📝 Log guardado en: {self.log_file}")
        print("="*70)
        
        return self.extraction_log
    
    def generate_report(self):
        """Genera un reporte detallado"""
        if not self.extraction_log:
            print("No hay datos para generar reporte")
            return
        
        report_file = os.path.join(
            os.path.dirname(self.images_dir),
            "web_extraction_report.txt"
        )
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("REPORTE DE EXTRACCIÓN ASÍNCRONA DE IMÁGENES DESDE WEB\n")
            f.write("="*70 + "\n\n")
            f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total de imágenes extraídas: {len(self.extraction_log)}\n\n")
            
            # Agrupar por URL fuente
            by_url = {}
            for entry in self.extraction_log:
                url = entry['source_url']
                if url not in by_url:
                    by_url[url] = []
                by_url[url].append(entry)
            
            for url, entries in by_url.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"URL: {url}\n")
                f.write(f"{'='*70}\n")
                f.write(f"Imágenes extraídas: {len(entries)}\n\n")
                
                for entry in entries:
                    f.write(f"  SKU: {entry['sku']}\n")
                    f.write(f"  Descripción: {entry['description']}\n")
                    f.write(f"  Score de Match: {entry['match_score']}\n")
                    f.write(f"  URL de Imagen: {entry['image_url']}\n")
                    f.write(f"  Alt Text: {entry['alt_text']}\n")
                    f.write(f"  Archivo: {os.path.basename(entry['image_path'])}\n")
                    f.write(f"  {'-'*68}\n")
        
        print(f"\n📄 Reporte generado en: {report_file}")


def main():
    """Función principal"""
    import sys
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    scraper = AsyncWebCatalogScraper(
        products_file=os.path.join(BASE_DIR, "products_parsed.json"),
        images_dir=os.path.join(BASE_DIR, "banco_imagenes")
    )
    
    # Leer URLs
    if len(sys.argv) > 1:
        urls = sys.argv[1:]
    else:
        urls_file = os.path.join(BASE_DIR, "catalog_urls.txt")
        if os.path.exists(urls_file):
            with open(urls_file, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        else:
            print("❌ No se proporcionaron URLs")
            return
    
    if not urls:
        print("❌ No se encontraron URLs para procesar")
        return
    
    # Ejecutar scraping asíncrono
    asyncio.run(scraper.scrape_multiple_urls_async(urls, min_match_score=30))
    
    # Generar reporte
    scraper.generate_report()
    
    print("\n✅ ¡Proceso completado!")
    print("\nLas imágenes extraídas están listas para ser procesadas por el curador.")


if __name__ == "__main__":
    main()
