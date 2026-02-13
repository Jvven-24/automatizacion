"""
Sistema de extracción de imágenes de productos desde catálogos PDF
Hace match automático con productos existentes y actualiza el banco de imágenes
"""
import os
import json
import re
from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
import io
from difflib import SequenceMatcher
from datetime import datetime

class PDFCatalogExtractor:
    """Extractor de imágenes de catálogos PDF con matching automático"""
    
    def __init__(self, products_file, images_dir, pdf_dir):
        self.products_file = products_file
        self.images_dir = images_dir
        self.pdf_dir = pdf_dir
        self.products = self.load_products()
        self.extraction_log = []
        
        # Crear directorio para imágenes extraídas
        self.extracted_dir = os.path.join(os.path.dirname(images_dir), "pdf_extracted")
        if not os.path.exists(self.extracted_dir):
            os.makedirs(self.extracted_dir)
    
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
    
    def extract_images_from_pdf(self, pdf_path):
        """Extrae todas las imágenes de un PDF"""
        print(f"\n📄 Procesando PDF: {os.path.basename(pdf_path)}")
        
        try:
            doc = fitz.open(pdf_path)
            images_extracted = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Extraer texto de la página para matching
                page_text = page.get_text()
                
                # Extraer imágenes
                image_list = page.get_images(full=True)
                
                print(f"  📄 Página {page_num + 1}: {len(image_list)} imágenes encontradas")
                
                for img_index, img_info in enumerate(image_list):
                    try:
                        xref = img_info[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]
                        
                        # Convertir a PIL Image
                        image = Image.open(io.BytesIO(image_bytes))
                        
                        # Filtrar imágenes muy pequeñas (probablemente logos o iconos)
                        if image.width < 100 or image.height < 100:
                            continue
                        
                        # Información de la imagen extraída
                        img_data = {
                            'pdf': os.path.basename(pdf_path),
                            'page': page_num + 1,
                            'index': img_index,
                            'image': image,
                            'ext': image_ext,
                            'width': image.width,
                            'height': image.height,
                            'page_text': page_text
                        }
                        
                        images_extracted.append(img_data)
                        
                    except Exception as e:
                        print(f"    ⚠️  Error extrayendo imagen {img_index}: {e}")
                        continue
            
            doc.close()
            print(f"  ✅ Total extraídas: {len(images_extracted)} imágenes válidas")
            return images_extracted
            
        except Exception as e:
            print(f"  ❌ Error procesando PDF: {e}")
            return []
    
    def find_matching_product(self, image_data):
        """Encuentra el producto que mejor coincide con la imagen"""
        page_text = image_data['page_text']
        best_match = None
        best_score = 0
        
        for product in self.products:
            # Buscar coincidencias en el texto de la página
            sku = product['sku']
            description = product['description']
            
            # Calcular score basado en SKU y descripción
            sku_in_text = sku.lower() in page_text.lower()
            
            # Extraer palabras clave de la descripción
            keywords = description.lower().split()
            keyword_matches = sum(1 for kw in keywords if len(kw) > 3 and kw in page_text.lower())
            
            # Calcular score de similitud
            desc_similarity = self.similarity_score(description, page_text)
            
            # Score combinado
            score = 0
            if sku_in_text:
                score += 50  # SKU exacto vale mucho
            score += keyword_matches * 5  # Cada palabra clave suma
            score += desc_similarity * 30  # Similitud general
            
            if score > best_score and score > 20:  # Umbral mínimo
                best_score = score
                best_match = product
        
        return best_match, best_score
    
    def save_extracted_image(self, image_data, product, score):
        """Guarda la imagen extraída y la asocia al producto"""
        sku = product['sku']
        description = product['description']
        
        # Nombre del archivo
        filename = f"{sku}_{self.sanitize_filename(description)}.jpg"
        filepath = os.path.join(self.images_dir, filename)
        
        # Guardar también en extracted para referencia
        extracted_filename = f"{sku}_from_{image_data['pdf']}_p{image_data['page']}.jpg"
        extracted_filepath = os.path.join(self.extracted_dir, extracted_filename)
        
        # Convertir a RGB si es necesario
        image = image_data['image']
        if image.mode in ('RGBA', 'LA', 'P'):
            # Crear fondo blanco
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
    
    def process_all_pdfs(self, min_match_score=30):
        """Procesa todos los PDFs en el directorio"""
        print("\n" + "="*70)
        print("🎯 EXTRACTOR DE IMÁGENES DE CATÁLOGOS PDF")
        print("="*70)
        
        pdf_files = list(Path(self.pdf_dir).glob("*.pdf"))
        
        if not pdf_files:
            print("❌ No se encontraron archivos PDF en el directorio")
            return
        
        print(f"\n📚 Encontrados {len(pdf_files)} archivos PDF")
        
        total_images_extracted = 0
        total_matches = 0
        
        for pdf_path in pdf_files:
            # Extraer imágenes del PDF
            images = self.extract_images_from_pdf(str(pdf_path))
            total_images_extracted += len(images)
            
            # Hacer matching con productos
            print(f"\n  🔍 Buscando coincidencias con productos...")
            
            for img_data in images:
                product, score = self.find_matching_product(img_data)
                
                if product and score >= min_match_score:
                    total_matches += 1
                    
                    # Guardar imagen
                    filepath, extracted_filepath = self.save_extracted_image(
                        img_data, product, score
                    )
                    
                    # Log
                    log_entry = {
                        'timestamp': datetime.now().isoformat(),
                        'pdf': img_data['pdf'],
                        'page': img_data['page'],
                        'sku': product['sku'],
                        'description': product['description'],
                        'match_score': round(score, 2),
                        'image_path': filepath,
                        'extracted_path': extracted_filepath
                    }
                    self.extraction_log.append(log_entry)
                    
                    print(f"    ✅ MATCH! SKU {product['sku']} (Score: {score:.1f})")
                    print(f"       📦 {product['description'][:60]}...")
                    print(f"       💾 Guardado en: {os.path.basename(filepath)}")
        
        # Guardar log
        self.save_extraction_log()
        
        # Resumen final
        print("\n" + "="*70)
        print("📊 RESUMEN DE EXTRACCIÓN")
        print("="*70)
        print(f"📄 PDFs procesados: {len(pdf_files)}")
        print(f"🖼️  Imágenes extraídas: {total_images_extracted}")
        print(f"✅ Matches encontrados: {total_matches}")
        print(f"📁 Imágenes guardadas en: {self.images_dir}")
        print(f"📁 Copias de referencia en: {self.extracted_dir}")
        print("="*70)
        
        return self.extraction_log
    
    def save_extraction_log(self):
        """Guarda el log de extracción"""
        log_file = os.path.join(
            os.path.dirname(self.images_dir),
            "pdf_extraction_log.json"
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
            "pdf_extraction_report.txt"
        )
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("REPORTE DE EXTRACCIÓN DE IMÁGENES DE CATÁLOGOS PDF\n")
            f.write("="*70 + "\n\n")
            f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total de imágenes extraídas: {len(self.extraction_log)}\n\n")
            
            # Agrupar por PDF
            by_pdf = {}
            for entry in self.extraction_log:
                pdf = entry['pdf']
                if pdf not in by_pdf:
                    by_pdf[pdf] = []
                by_pdf[pdf].append(entry)
            
            for pdf, entries in by_pdf.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"PDF: {pdf}\n")
                f.write(f"{'='*70}\n")
                f.write(f"Imágenes extraídas: {len(entries)}\n\n")
                
                for entry in entries:
                    f.write(f"  SKU: {entry['sku']}\n")
                    f.write(f"  Descripción: {entry['description']}\n")
                    f.write(f"  Página: {entry['page']}\n")
                    f.write(f"  Score de Match: {entry['match_score']}\n")
                    f.write(f"  Archivo: {os.path.basename(entry['image_path'])}\n")
                    f.write(f"  {'-'*68}\n")
        
        print(f"📄 Reporte generado en: {report_file}")


def main():
    """Función principal"""
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    extractor = PDFCatalogExtractor(
        products_file=os.path.join(BASE_DIR, "products_parsed.json"),
        images_dir=os.path.join(BASE_DIR, "banco_imagenes"),
        pdf_dir=os.path.join(BASE_DIR, "catalogo pdf")
    )
    
    # Procesar todos los PDFs
    extractor.process_all_pdfs(min_match_score=30)
    
    # Generar reporte
    extractor.generate_report()
    
    print("\n✅ ¡Proceso completado!")
    print("\nLas imágenes extraídas están listas para ser procesadas por el curador.")
    print("El curador las analizará automáticamente con el sistema de verificación multi-nivel.")


if __name__ == "__main__":
    main()
