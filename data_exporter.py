"""
Sistema de exportación de datos de productos con imágenes
Soporta múltiples formatos: JSON, CSV, Excel
"""
import json
import csv
import os
from datetime import datetime
import base64

class DataExporter:
    """Exportador de datos de productos con imágenes"""
    
    def __init__(self, products_file=None, curation_status_file=None, images_dir=None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Usar archivo de productos principal
        self.products_file = products_file or os.path.join(base_dir, "products_parsed.json")
        
        self.curation_status_file = curation_status_file or os.path.join(base_dir, "curation_status.json")
        self.images_dir = images_dir or os.path.join(base_dir, "banco_imagenes")
        self.export_dir = "exports"
        
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)
    
    def load_data(self):
        """Carga todos los datos necesarios"""
        # Cargar productos
        with open(self.products_file, 'r', encoding='utf-8') as f:
            products = json.load(f)
        
        # Cargar estado de curación
        if os.path.exists(self.curation_status_file):
            with open(self.curation_status_file, 'r', encoding='utf-8') as f:
                curation_status = json.load(f)
        else:
            curation_status = {}
        
        return products, curation_status
    
    def get_enriched_products(self):
        """
        Obtiene productos enriquecidos con información de imágenes y calidad
        
        Returns:
            Lista de productos con toda la información
        """
        products, curation_status = self.load_data()
        enriched_products = []
        
        # Listar archivos físicos para búsqueda rápida
        try:
            physical_files = os.listdir(self.images_dir)
        except:
            physical_files = []
        
        for product in products:
            sku = str(product['sku'])
            enriched = product.copy()
            
            # 1. Buscar imagen física (Prioridad: lo que diga el JSON, si no, lo que haya en la carpeta)
            image_filename = None
            if sku in curation_status:
                image_filename = curation_status[sku].get('filename') or curation_status[sku].get('image_filename')
            
            # Si no hay nombre en JSON o el archivo no existe, buscar el primero que coincida con el SKU
            if not image_filename or not os.path.exists(os.path.join(self.images_dir, image_filename)):
                match = next((f for f in physical_files if f.startswith(f"{sku}_") or f.startswith(f"{sku}.")), None)
                if match:
                    image_filename = match

            # 2. Rellenar información de curación
            if sku in curation_status:
                status_info = curation_status[sku]
                enriched['image_status'] = status_info.get('status', 'PENDING')
                enriched['image_filename'] = image_filename
                enriched['quality_score'] = status_info.get('metrics', {}).get('total', status_info.get('quality_score', 0))
                enriched['quality_metrics'] = status_info.get('metrics', {})
                enriched['curation_timestamp'] = status_info.get('timestamp', None)
                enriched['retry_count'] = status_info.get('retry_count', 0)
                enriched['manual_skip'] = status_info.get('manual_skip', False)
                enriched['skip_reason'] = status_info.get('skip_reason', '')
            else:
                enriched['image_status'] = 'PENDING'
                enriched['image_filename'] = image_filename
                enriched['quality_score'] = 0
                enriched['quality_metrics'] = {}
                enriched['curation_timestamp'] = None
                enriched['retry_count'] = 0

            # 3. Validar ruta final
            if enriched['image_filename']:
                image_path = os.path.join(self.images_dir, enriched['image_filename'])
                if os.path.exists(image_path):
                    enriched['image_path'] = image_path
                    # Forzar estado si tiene imagen física pero está en PENDING
                    if enriched['image_status'] == 'PENDING':
                         enriched['image_status'] = 'OK' # Asumir OK si existe pero no se ha procesado
                else:
                    enriched['image_path'] = None
            else:
                enriched['image_path'] = None
            
            enriched_products.append(enriched)
        
        return enriched_products
    
    def export_to_json(self, filename=None, include_base64_images=False):
        """
        Exporta datos a JSON
        
        Args:
            filename: Nombre del archivo (opcional)
            include_base64_images: Si True, incluye las imágenes en base64
        
        Returns:
            Ruta del archivo exportado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.json"
        
        filepath = os.path.join(self.export_dir, filename)
        products = self.get_enriched_products()
        
        # Incluir imágenes en base64 si se solicita
        if include_base64_images:
            for product in products:
                if product.get('image_path') and os.path.exists(product['image_path']):
                    try:
                        with open(product['image_path'], 'rb') as img_file:
                            img_data = base64.b64encode(img_file.read()).decode('utf-8')
                            product['image_base64'] = img_data
                    except Exception as e:
                        product['image_base64'] = None
                        product['image_error'] = str(e)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(products, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Exportado a JSON: {filepath}")
        return filepath
    
    def export_to_csv(self, filename=None):
        """
        Exporta datos a CSV
        
        Args:
            filename: Nombre del archivo (opcional)
        
        Returns:
            Ruta del archivo exportado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.csv"
        
        filepath = os.path.join(self.export_dir, filename)
        products = self.get_enriched_products()
        
        if not products:
            print("No hay productos para exportar")
            return None
        
        # Definir campos para CSV
        fieldnames = [
            'sku', 'description', 'tag', 'search_query',
            'image_status', 'image_filename', 'image_path',
            'quality_score', 'retry_count', 'curation_timestamp'
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            
            for product in products:
                # Convertir timestamp a formato legible
                if product.get('curation_timestamp'):
                    product['curation_timestamp'] = datetime.fromtimestamp(
                        product['curation_timestamp']
                    ).strftime('%Y-%m-%d %H:%M:%S')
                
                writer.writerow(product)
        
        print(f"✅ Exportado a CSV: {filepath}")
        return filepath
    
    def export_to_excel(self, filename=None):
        """
        Exporta datos a Excel
        
        Args:
            filename: Nombre del archivo (opcional)
        
        Returns:
            Ruta del archivo exportado
        """
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            print("❌ Error: openpyxl no está instalado. Instala con: pip install openpyxl")
            return None
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"products_export_{timestamp}.xlsx"
        
        filepath = os.path.join(self.export_dir, filename)
        products = self.get_enriched_products()
        
        # Crear workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Products"
        
        # Definir headers
        headers = [
            'SKU', 'Descripción', 'Tag', 'Query de Búsqueda',
            'Estado Imagen', 'Archivo Imagen', 'Puntaje Calidad',
            'Intentos', 'Fecha Curación'
        ]
        
        # Estilo para headers
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        # Escribir headers
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Escribir datos
        for row, product in enumerate(products, 2):
            ws.cell(row=row, column=1, value=product['sku'])
            ws.cell(row=row, column=2, value=product['description'])
            ws.cell(row=row, column=3, value=product['tag'])
            ws.cell(row=row, column=4, value=product['search_query'])
            ws.cell(row=row, column=5, value=product['image_status'])
            ws.cell(row=row, column=6, value=product['image_filename'])
            ws.cell(row=row, column=7, value=product['quality_score'])
            ws.cell(row=row, column=8, value=product['retry_count'])
            
            # Formatear timestamp
            if product.get('curation_timestamp'):
                timestamp_str = datetime.fromtimestamp(
                    product['curation_timestamp']
                ).strftime('%Y-%m-%d %H:%M:%S')
                ws.cell(row=row, column=9, value=timestamp_str)
            
            # Colorear según estado
            status_cell = ws.cell(row=row, column=5)
            if product['image_status'] == 'EXCELLENT':
                status_cell.fill = PatternFill(start_color="00B050", end_color="00B050", fill_type="solid")
            elif product['image_status'] == 'OK':
                status_cell.fill = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
            elif product['image_status'] == 'WARNING':
                status_cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
            elif product['image_status'] == 'REJECTED':
                status_cell.fill = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")
                status_cell.font = Font(color="FFFFFF")
        
        # Ajustar ancho de columnas
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 20
        
        wb.save(filepath)
        print(f"✅ Exportado a Excel: {filepath}")
        return filepath
    
    def export_statistics(self, filename=None):
        """
        Exporta estadísticas del procesamiento
        
        Args:
            filename: Nombre del archivo (opcional)
        
        Returns:
            Ruta del archivo exportado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"statistics_{timestamp}.json"
        
        filepath = os.path.join(self.export_dir, filename)
        products = self.get_enriched_products()
        
        # Calcular estadísticas
        total = len(products)
        excellent = sum(1 for p in products if p['image_status'] == 'EXCELLENT')
        ok = sum(1 for p in products if p['image_status'] == 'OK')
        warning = sum(1 for p in products if p['image_status'] == 'WARNING')
        rejected = sum(1 for p in products if p['image_status'] == 'REJECTED')
        pending = sum(1 for p in products if p['image_status'] == 'PENDING')
        
        # Calcular puntaje promedio
        scores = [p['quality_score'] for p in products if p['quality_score'] > 0]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        # Productos por tag
        tags_count = {}
        for p in products:
            tag = p.get('tag', 'Unknown')
            tags_count[tag] = tags_count.get(tag, 0) + 1
        
        statistics = {
            "generated_at": datetime.now().isoformat(),
            "total_products": total,
            "status_distribution": {
                "excellent": excellent,
                "ok": ok,
                "warning": warning,
                "rejected": rejected,
                "pending": pending
            },
            "percentages": {
                "excellent": round(excellent / total * 100, 2) if total > 0 else 0,
                "ok": round(ok / total * 100, 2) if total > 0 else 0,
                "warning": round(warning / total * 100, 2) if total > 0 else 0,
                "rejected": round(rejected / total * 100, 2) if total > 0 else 0,
                "pending": round(pending / total * 100, 2) if total > 0 else 0
            },
            "average_quality_score": round(avg_score, 2),
            "products_by_tag": tags_count
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(statistics, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Estadísticas exportadas: {filepath}")
        return filepath
    
    def export_all(self):
        """Exporta en todos los formatos disponibles"""
        print("\n📦 Exportando datos en todos los formatos...")
        
        results = {
            "json": self.export_to_json(),
            "csv": self.export_to_csv(),
            "excel": self.export_to_excel(),
            "statistics": self.export_statistics()
        }
        
        print("\n✅ Exportación completa!")
        return results


if __name__ == "__main__":
    # Ejemplo de uso
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    exporter = DataExporter(
        products_file=os.path.join(BASE_DIR, "products_parsed.json"),
        curation_status_file=os.path.join(BASE_DIR, "curation_status.json"),
        images_dir=os.path.join(BASE_DIR, "banco_imagenes")
    )
    
    # Exportar todo
    exporter.export_all()
