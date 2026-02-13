"""
Sistema de extracción de imágenes desde catálogos web
Scraping inteligente de páginas de productos con matching automático
"""
import os
import json
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from PIL import Image
from io import BytesIO
from datetime import datetime
from difflib import SequenceMatcher
import time

class WebCatalogScraper:
    """Extractor de imágenes desde catálogos web"""
    
    def __init__(self, products_file, images_dir):
        self.products_file = products_file
        self.images_dir = images_dir
        self.products = self.load_products()
        self.extraction_log = []
        
        # Headers para simular navegador
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Crear directorio para imágenes web
        self.web_extracted_dir = os.path.join(os.path.dirname(images_dir), "web_extracted")
        if not os.path.exists(self.web_extracted_dir):
            os.makedirs(self.web_extracted_dir)
    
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
    
    def download_image(self, url):
        """Descarga una imagen desde una URL"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            # Verificar que es una imagen
            content_type = response.headers.get('content-type', '')
            if 'image' not in content_type.lower():
                return None
            
            # Convertir a PIL Image
            image = Image.open(BytesIO(response.content))
            
            # Filtrar imágenes muy pequeñas
            if image.width < 200 or image.height < 200:
                return None
            
            return image
            
        except Exception as e:
            print(f"      ⚠️  Error descargando {url}: {e}")
            return None
    
    def extract_images_from_url(self, url):
        """Extrae todas las imágenes de una URL"""
        print(f"\n🌐 Procesando URL: {url}")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extraer texto de la página
            page_text = soup.get_text()
            
            # Encontrar todas las imágenes
            images = []
            
            # Buscar en tags <img>
            for img_tag in soup.find_all('img'):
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
                
                # Buscar texto cercano (en el padre)
                parent_text = ''
                if img_tag.parent:
                    parent_text = img_tag.parent.get_text(strip=True)
                
                images.append({
                    'url': img_url,
                    'alt': alt_text,
                    'title': title,
                    'context': parent_text,
                    'page_text': page_text
                })
            
            print(f"  ✅ Encontradas {len(images)} imágenes")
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
            
            # Similitud con alt text (más importante)
            alt_similarity = self.similarity_score(description, image_data['alt'])
            
            # Similitud con contexto
            context_similarity = self.similarity_score(description, image_data['context'])
            
            # Score combinado
            score = 0
            if sku_in_text:
                score += 60  # SKU exacto vale mucho
            score += keyword_matches * 8  # Cada palabra clave suma
            score += alt_similarity * 25  # Alt text es importante
            score += context_similarity * 15  # Contexto también ayuda
            
            if score > best_score and score > 25:  # Umbral mínimo
                best_score = score
                best_match = product
        
        return best_match, best_score
    
    def save_extracted_image(self, image, image_data, product, score):
        """Guarda la imagen extraída y la asocia al producto"""
        sku = product['sku']
        description = product['description']
        
        # Nombre del archivo
        filename = f"{sku}_{self.sanitize_filename(description)}.jpg"
        filepath = os.path.join(self.images_dir, filename)
        
        # Guardar también en web_extracted para referencia
        url_hash = abs(hash(image_data['url'])) % 10000
        extracted_filename = f"{sku}_web_{url_hash}.jpg"
        extracted_filepath = os.path.join(self.web_extracted_dir, extracted_filename)
        
        # Convertir a RGB si es necesario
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
    
    def scrape_url(self, url, min_match_score=30):
        """Scrape una URL específica"""
        images_data = self.extract_images_from_url(url)
        
        if not images_data:
            return 0
        
        matches_found = 0
        print(f"\n  🔍 Buscando coincidencias con productos...")
        
        for img_data in images_data:
            # Descargar imagen
            image = self.download_image(img_data['url'])
            
            if image is None:
                continue
            
            # Hacer matching con productos
            product, score = self.find_matching_product(img_data)
            
            if product and score >= min_match_score:
                matches_found += 1
                
                # Guardar imagen
                filepath, extracted_filepath = self.save_extracted_image(
                    image, img_data, product, score
                )
                
                # Log
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'source_url': url,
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
                
                print(f"    ✅ MATCH! SKU {product['sku']} (Score: {score:.1f})")
                print(f"       📦 {product['description'][:60]}...")
                print(f"       💾 Guardado en: {os.path.basename(filepath)}")
                
                # Pequeña pausa para no sobrecargar el servidor
                time.sleep(0.5)
        
        return matches_found
    
    def scrape_multiple_urls(self, urls, min_match_score=30):
        """Scrape múltiples URLs"""
        print("\n" + "="*70)
        print("🌐 EXTRACTOR DE IMÁGENES DESDE CATÁLOGOS WEB")
        print("="*70)
        
        total_matches = 0
        
        for i, url in enumerate(urls, 1):
            print(f"\n[{i}/{len(urls)}] Procesando: {url}")
            matches = self.scrape_url(url, min_match_score)
            total_matches += matches
            
            # Pausa entre URLs
            if i < len(urls):
                time.sleep(2)
        
        # Guardar log
        self.save_extraction_log()
        
        # Resumen final
        print("\n" + "="*70)
        print("📊 RESUMEN DE EXTRACCIÓN WEB")
        print("="*70)
        print(f"🌐 URLs procesadas: {len(urls)}")
        print(f"✅ Matches encontrados: {total_matches}")
        print(f"📁 Imágenes guardadas en: {self.images_dir}")
        print(f"📁 Copias de referencia en: {self.web_extracted_dir}")
        print("="*70)
        
        return self.extraction_log
    
    def save_extraction_log(self):
        """Guarda el log de extracción"""
        log_file = os.path.join(
            os.path.dirname(self.images_dir),
            "web_extraction_log.json"
        )
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(self.extraction_log, f, indent=2, ensure_ascii=False)
        
        print(f"\n📝 Log guardado en: {log_file}")
    
    def generate_report(self):
        """Genera un reporte detallado de la extracción"""
        if not self.extraction_log:
            print("No hay datos para generar reporte")
            return
        
        report_file = os.path.join(
            os.path.dirname(self.images_dir),
            "web_extraction_report.txt"
        )
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("REPORTE DE EXTRACCIÓN DE IMÁGENES DESDE WEB\n")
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
        
        print(f"📄 Reporte generado en: {report_file}")


def main():
    """Función principal para uso desde línea de comandos"""
    import sys
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    scraper = WebCatalogScraper(
        products_file=os.path.join(BASE_DIR, "products_parsed.json"),
        images_dir=os.path.join(BASE_DIR, "banco_imagenes")
    )
    
    # Leer URLs desde argumentos o archivo
    if len(sys.argv) > 1:
        urls = sys.argv[1:]
    else:
        # Intentar leer desde archivo urls.txt
        urls_file = os.path.join(BASE_DIR, "catalog_urls.txt")
        if os.path.exists(urls_file):
            with open(urls_file, 'r', encoding='utf-8') as f:
                urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        else:
            print("❌ No se proporcionaron URLs")
            print("\nUso:")
            print("  python web_catalog_scraper.py <url1> <url2> ...")
            print("  O crear archivo 'catalog_urls.txt' con una URL por línea")
            return
    
    if not urls:
        print("❌ No se encontraron URLs para procesar")
        return
    
    # Procesar URLs
    scraper.scrape_multiple_urls(urls, min_match_score=30)
    
    # Generar reporte
    scraper.generate_report()
    
    print("\n✅ ¡Proceso completado!")
    print("\nLas imágenes extraídas están listas para ser procesadas por el curador.")


if __name__ == "__main__":
    main()
