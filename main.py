"""
Script principal mejorado para ejecutar el sistema de curación de imágenes
con verificación multi-nivel, notificaciones y API REST
"""
import os
import sys
import argparse
import subprocess
import time
from datetime import datetime

# Agregar el directorio actual al path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

def print_banner():
    """Muestra el banner del sistema"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   🎯 SISTEMA DE CURACIÓN DE IMÁGENES DE PRODUCTOS           ║
║      Con Verificación Multi-Nivel y Notificaciones          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Verifica que todas las dependencias estén instaladas"""
    print("\n🔍 Verificando dependencias...")
    
    required_packages = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'plyer': 'plyer',
        'duckduckgo_search': 'duckduckgo-search',
        'requests': 'requests',
        'PIL': 'Pillow'
    }
    
    missing = []
    for package, pip_name in required_packages.items():
        try:
            __import__(package)
            print(f"   ✅ {pip_name}")
        except ImportError:
            print(f"   ❌ {pip_name} - NOT INSTALLED")
            missing.append(pip_name)
    
    # Verificar OpenCV (opcional)
    try:
        import cv2
        print(f"   ✅ opencv-python (RECOMMENDED)")
    except ImportError:
        print(f"   ⚠️  opencv-python - NOT INSTALLED (using PIL fallback)")
    
    # Verificar openpyxl (opcional)
    try:
        import openpyxl
        print(f"   ✅ openpyxl (for Excel export)")
    except ImportError:
        print(f"   ⚠️  openpyxl - NOT INSTALLED (Excel export disabled)")
    
    if missing:
        print(f"\n❌ Faltan dependencias. Instala con:")
        print(f"   pip install {' '.join(missing)}")
        return False
    
    print("\n✅ Todas las dependencias requeridas están instaladas!\n")
    return True

def run_curator():
    """Ejecuta el servicio de curación"""
    print("\n🚀 Iniciando servicio de curación...")
    print("   Presiona Ctrl+C para detener\n")
    
    try:
        from curation.curator_service import main_loop
        main_loop()
    except KeyboardInterrupt:
        print("\n\n⏹️  Servicio de curación detenido por el usuario")
    except Exception as e:
        print(f"\n❌ Error ejecutando el curador: {e}")
        import traceback
        traceback.print_exc()

def run_api():
    """Ejecuta el servidor API"""
    print("\n🚀 Iniciando servidor API...")
    print("   API estará disponible en: http://localhost:5000")
    print("   Documentación: http://localhost:5000/api/docs")
    print("   Presiona Ctrl+C para detener\n")
    
    try:
        from api_server import app
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n\n⏹️  Servidor API detenido por el usuario")
    except Exception as e:
        print(f"\n❌ Error ejecutando la API: {e}")
        import traceback
        traceback.print_exc()

def run_both():
    """Ejecuta tanto el curador como la API en procesos separados"""
    print("\n🚀 Iniciando sistema completo...")
    print("   Curador: Procesando imágenes en segundo plano")
    print("   API: http://localhost:5000")
    print("   Presiona Ctrl+C para detener ambos servicios\n")
    
    import threading
    
    def run_curator_thread():
        try:
            from curation.curator_service import main_loop
            main_loop()
        except Exception as e:
            print(f"❌ Error en curador: {e}")
    
    def run_api_thread():
        try:
            from api_server import app
            app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
        except Exception as e:
            print(f"❌ Error en API: {e}")
    
    # Crear threads
    curator_thread = threading.Thread(target=run_curator_thread, daemon=True)
    api_thread = threading.Thread(target=run_api_thread, daemon=True)
    
    # Iniciar threads
    curator_thread.start()
    time.sleep(2)  # Dar tiempo al curador para iniciar
    api_thread.start()
    
    try:
        # Mantener el programa corriendo
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Sistema detenido por el usuario")

def export_data(format_type='all'):
    """Exporta los datos"""
    print(f"\n📦 Exportando datos en formato: {format_type}...")
    
    try:
        from data_exporter import DataExporter
        
        exporter = DataExporter(
            products_file=os.path.join(BASE_DIR, "products_parsed.json"),
            curation_status_file=os.path.join(BASE_DIR, "curation_status.json"),
            images_dir=os.path.join(BASE_DIR, "banco_imagenes")
        )
        
        if format_type == 'json':
            exporter.export_to_json()
        elif format_type == 'csv':
            exporter.export_to_csv()
        elif format_type == 'excel':
            exporter.export_to_excel()
        elif format_type == 'statistics':
            exporter.export_statistics()
        elif format_type == 'all':
            exporter.export_all()
        else:
            print(f"❌ Formato desconocido: {format_type}")
            print("   Formatos válidos: json, csv, excel, statistics, all")
            return
        
        print("\n✅ Exportación completada!")
        
    except Exception as e:
        print(f"\n❌ Error exportando datos: {e}")
        import traceback
        traceback.print_exc()

def show_statistics():
    """Muestra estadísticas del sistema"""
    print("\n📊 Estadísticas del Sistema\n")
    
    try:
        from data_exporter import DataExporter
        
        exporter = DataExporter(
            products_file=os.path.join(BASE_DIR, "products_parsed.json"),
            curation_status_file=os.path.join(BASE_DIR, "curation_status.json"),
            images_dir=os.path.join(BASE_DIR, "banco_imagenes")
        )
        
        products = exporter.get_enriched_products()
        
        # Calcular estadísticas
        total = len(products)
        excellent = sum(1 for p in products if p['image_status'] == 'EXCELLENT')
        ok = sum(1 for p in products if p['image_status'] == 'OK')
        warning = sum(1 for p in products if p['image_status'] == 'WARNING')
        rejected = sum(1 for p in products if p['image_status'] == 'REJECTED')
        pending = sum(1 for p in products if p['image_status'] == 'PENDING')
        
        # Puntajes
        scores = [p['quality_score'] for p in products if p['quality_score'] > 0]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        print(f"Total de Productos: {total}")
        print(f"\n{'='*50}")
        print(f"Estado de Imágenes:")
        print(f"  🎯 Excelentes:  {excellent:4d} ({excellent/total*100:5.1f}%)")
        print(f"  ✅ OK:          {ok:4d} ({ok/total*100:5.1f}%)")
        print(f"  ⚠️  Advertencia: {warning:4d} ({warning/total*100:5.1f}%)")
        print(f"  ❌ Rechazadas:  {rejected:4d} ({rejected/total*100:5.1f}%)")
        print(f"  ⏳ Pendientes:  {pending:4d} ({pending/total*100:5.1f}%)")
        print(f"\n{'='*50}")
        print(f"Calidad Promedio: {avg_score:.2f}/100")
        print(f"{'='*50}\n")
        
        # Top 5 productos
        top_products = sorted(
            [p for p in products if p['quality_score'] > 0],
            key=lambda x: x['quality_score'],
            reverse=True
        )[:5]
        
        if top_products:
            print("🏆 Top 5 Mejores Imágenes:")
            for i, p in enumerate(top_products, 1):
                print(f"  {i}. SKU {p['sku']} - {p['quality_score']:.1f}/100")
                print(f"     {p['description'][:60]}...")
            print()
        
    except Exception as e:
        print(f"❌ Error obteniendo estadísticas: {e}")
        import traceback
        traceback.print_exc()

def extract_from_pdfs():
    """Extrae imágenes de catálogos PDF"""
    print("\n📄 Extrayendo imágenes de catálogos PDF...")
    
    try:
        from pdf_catalog_extractor import PDFCatalogExtractor
        
        extractor = PDFCatalogExtractor(
            products_file=os.path.join(BASE_DIR, "products_parsed.json"),
            images_dir=os.path.join(BASE_DIR, "banco_imagenes"),
            pdf_dir=os.path.join(BASE_DIR, "catalogo pdf")
        )
        
        # Procesar PDFs
        extractor.process_all_pdfs(min_match_score=30)
        
        # Generar reporte
        extractor.generate_report()
        
        print("\n✅ ¡Extracción completada!")
        print("\nLas imágenes extraídas están en 'banco_imagenes/'")
        print("El curador las procesará automáticamente.")
        
    except Exception as e:
        print(f"\n❌ Error extrayendo imágenes de PDFs: {e}")
        import traceback
        traceback.print_exc()

def extract_from_web():
    """Extrae imágenes de catálogos web (versión asíncrona con progreso en tiempo real)"""
    print("\n🌐 Extrayendo imágenes de catálogos web...")
    print("⚡ Modo: Procesamiento asíncrono en tiempo real")
    
    try:
        import asyncio
        from async_web_scraper import AsyncWebCatalogScraper
        
        # Leer URLs desde archivo
        urls_file = os.path.join(BASE_DIR, "catalog_urls.txt")
        
        if not os.path.exists(urls_file):
            print(f"\n⚠️  No se encontró el archivo '{urls_file}'")
            print("\nCreando archivo de ejemplo...")
            
            with open(urls_file, 'w', encoding='utf-8') as f:
                f.write("# Archivo de URLs de catálogos web\n")
                f.write("# Una URL por línea. Las líneas que empiezan con # son comentarios.\n")
                f.write("#\n")
                f.write("# Ejemplos:\n")
                f.write("# https://ejemplo.com/catalogo/electrodomesticos\n")
                f.write("# https://tienda.com/productos/televisores\n")
                f.write("#\n")
                f.write("# Agrega tus URLs aquí:\n\n")
            
            print(f"✅ Archivo creado: {urls_file}")
            print("\nPor favor, edita el archivo y agrega las URLs de los catálogos.")
            print("Luego ejecuta nuevamente: python main.py extract-web")
            return
        
        # Leer URLs
        with open(urls_file, 'r', encoding='utf-8') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        if not urls:
            print(f"\n⚠️  No se encontraron URLs en '{urls_file}'")
            print("\nAgrega URLs de catálogos web (una por línea) y vuelve a ejecutar.")
            return
        
        print(f"\n📋 Encontradas {len(urls)} URLs para procesar")
        print("💡 Verás las imágenes aparecer en tiempo real mientras se descargan\n")
        
        scraper = AsyncWebCatalogScraper(
            products_file=os.path.join(BASE_DIR, "products_parsed.json"),
            images_dir=os.path.join(BASE_DIR, "banco_imagenes")
        )
        
        # Procesar URLs de forma asíncrona
        asyncio.run(scraper.scrape_multiple_urls_async(urls, min_match_score=30))
        
        # Generar reporte
        scraper.generate_report()
        
        print("\n✅ ¡Extracción completada!")
        print("\nLas imágenes extraídas están en 'banco_imagenes/'")
        print("El curador las procesará automáticamente.")
        print(f"\n📊 Total de matches: {scraper.matches_found}")
        print(f"📸 Imágenes procesadas: {scraper.images_processed}")
        
    except Exception as e:
        print(f"\n❌ Error extrayendo imágenes de web: {e}")
        import traceback
        traceback.print_exc()

def run_parallel_search():
    """Ejecuta la búsqueda de imágenes en paralelo multiconsola"""
    print("\n🚀 Iniciando búsqueda de imágenes en PARALELO...")
    print("🖥️  Se abrirán consolas independientes para multitasking\n")
    
    try:
        from parallel_search import main as parallel_main
        parallel_main()
    except Exception as e:
        print(f"\n❌ Error iniciando búsqueda paralela: {e}")

def main():
    """Función principal"""
    print_banner()
    
    parser = argparse.ArgumentParser(
        description='Sistema de Curación de Imágenes de Productos',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py curator          # Ejecuta solo el curador
  python main.py api              # Ejecuta solo la API
  python main.py both             # Ejecuta curador + API
  python main.py extract-pdf      # Extrae imágenes de PDFs
  python main.py extract-web      # Extrae imágenes de catálogos web
  python main.py parallel-search  # Búsqueda MULTI-TASKING en paralelo
  python main.py export --format json
  python main.py stats            # Muestra estadísticas
        """
    )
    
    parser.add_argument(
        'command',
        choices=['curator', 'api', 'both', 'export', 'stats', 'check', 'extract-pdf', 'extract-web', 'parallel-search'],
        help='Comando a ejecutar'
    )
    
    parser.add_argument(
        '--format',
        choices=['json', 'csv', 'excel', 'statistics', 'all'],
        default='all',
        help='Formato de exportación (solo para comando export)'
    )
    
    parser.add_argument(
        '--skip-check',
        action='store_true',
        help='Omitir verificación de dependencias'
    )
    
    args = parser.parse_args()
    
    # Verificar dependencias
    if not args.skip_check and args.command != 'check':
        if not check_dependencies():
            sys.exit(1)
    
    # Ejecutar comando
    if args.command == 'check':
        check_dependencies()
    elif args.command == 'curator':
        run_curator()
    elif args.command == 'api':
        run_api()
    elif args.command == 'both':
        run_both()
    elif args.command == 'export':
        export_data(args.format)
    elif args.command == 'stats':
        show_statistics()
    elif args.command == 'extract-pdf':
        extract_from_pdfs()
    elif args.command == 'extract-web':
        extract_from_web()
    elif args.command == 'parallel-search':
        run_parallel_search()

if __name__ == "__main__":
    main()
