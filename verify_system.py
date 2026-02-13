"""
Script de verificación final del sistema
Verifica que todo esté listo para ejecutar
"""
import json
import os
from pathlib import Path

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def check_mark(condition):
    return "✓" if condition else "✗"

def main():
    print_section("VERIFICACIÓN FINAL DEL SISTEMA")
    
    # 1. Verificar archivos principales
    print("\n1. ARCHIVOS PRINCIPALES:")
    files_to_check = {
        'products_parsed.json': 'Base de datos de productos',
        'products_list.txt': 'Lista de productos en texto',
        'main.py': 'Sistema principal',
        'api_server.py': 'Servidor API',
        'search_worker.py': 'Workers de búsqueda',
        'add_new_products.py': 'Script para agregar productos',
        'run_complete_system.py': 'Script de ejecución completa',
        'data_exporter.py': 'Exportador de datos',
        'README_COMPLETO.md': 'Documentación completa'
    }
    
    all_files_ok = True
    for file, desc in files_to_check.items():
        exists = Path(file).exists()
        all_files_ok = all_files_ok and exists
        print(f"  {check_mark(exists)} {file:30s} - {desc}")
    
    # 2. Verificar directorios
    print("\n2. DIRECTORIOS:")
    dirs_to_check = {
        'banco_imagenes': 'Imágenes aprobadas',
        'rejected': 'Imágenes rechazadas',
        'exports': 'Exportaciones',
        'curation': 'Módulo de curación'
    }
    
    all_dirs_ok = True
    for dir_name, desc in dirs_to_check.items():
        exists = Path(dir_name).exists()
        all_dirs_ok = all_dirs_ok and exists
        print(f"  {check_mark(exists)} {dir_name:30s} - {desc}")
    
    # 3. Verificar productos
    print("\n3. BASE DE DATOS DE PRODUCTOS:")
    try:
        with open('products_parsed.json', 'r', encoding='utf-8') as f:
            products = json.load(f)
        
        print(f"  ✓ Total de productos: {len(products)}")
        
        # Contar por categorías
        tags = {}
        for p in products:
            tag = p.get('tag', 'Sin categoría')
            if tag:
                tags[tag] = tags.get(tag, 0) + 1
        
        print(f"  ✓ Categorías diferentes: {len(tags)}")
        print("\n  Top 10 categorías:")
        for i, (tag, count) in enumerate(sorted(tags.items(), key=lambda x: x[1], reverse=True)[:10], 1):
            print(f"    {i:2d}. {tag:25s} : {count:3d} productos")
        
        products_ok = len(products) > 0
    except Exception as e:
        print(f"  ✗ Error al leer productos: {e}")
        products_ok = False
    
    # 4. Verificar dependencias de Python
    print("\n4. DEPENDENCIAS DE PYTHON:")
    required_modules = [
        'flask',
        'requests',
        'Pillow',
        'openpyxl',
        'google',
        'bs4'
    ]
    
    all_modules_ok = True
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError:
            print(f"  ✗ {module} - NO INSTALADO")
            all_modules_ok = False
    
    # 5. Resumen final
    print_section("RESUMEN FINAL")
    
    all_ok = all_files_ok and all_dirs_ok and products_ok and all_modules_ok
    
    if all_ok:
        print("\n  ✓✓✓ SISTEMA LISTO PARA EJECUTAR ✓✓✓")
        print("\n  Para iniciar el sistema completo, ejecuta:")
        print("    python run_complete_system.py")
        print("\n  O ejecuta directamente:")
        print("    python main.py")
    else:
        print("\n  ⚠ ADVERTENCIAS ENCONTRADAS")
        if not all_files_ok:
            print("    - Faltan algunos archivos principales")
        if not all_dirs_ok:
            print("    - Faltan algunos directorios")
        if not products_ok:
            print("    - Problema con la base de datos de productos")
        if not all_modules_ok:
            print("    - Faltan dependencias de Python")
            print("    - Ejecuta: pip install -r requirements.txt")
    
    print("\n" + "="*70)
    
    # 6. Información adicional
    print("\n📊 ESTADÍSTICAS:")
    print(f"  • Total de productos: {len(products) if products_ok else 'N/A'}")
    print(f"  • Archivos verificados: {len(files_to_check)}")
    print(f"  • Directorios verificados: {len(dirs_to_check)}")
    
    print("\n🔗 ENLACES ÚTILES:")
    print("  • API Server: http://localhost:5000")
    print("  • Estado: http://localhost:5000/status")
    print("  • Estadísticas: http://localhost:5000/stats")
    
    print("\n📁 ARCHIVOS DE SALIDA:")
    print("  • Imágenes aprobadas: banco_imagenes/")
    print("  • Imágenes rechazadas: rejected/")
    print("  • Exportaciones: exports/")
    print("  • Logs: notifications_log.json, curation_status.json")
    
    print("\n")

if __name__ == "__main__":
    main()
