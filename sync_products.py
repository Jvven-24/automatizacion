#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para sincronizar productos del gestor HTML con el sistema de recolección
"""

import json
import os
from datetime import datetime

def sync_products_from_browser():
    """
    Lee los productos guardados en localStorage del navegador y los sincroniza
    con products_parsed.json para que el sistema de recolección los use
    """
    
    print("=" * 70)
    print("🔄 SINCRONIZACIÓN DE PRODUCTOS")
    print("=" * 70)
    print()
    
    # Instrucciones para el usuario
    print("📋 INSTRUCCIONES:")
    print()
    print("1. Abre el Gestor de Productos (product_manager.html) en tu navegador")
    print("2. Haz clic en el botón '📤 Exportar JSON'")
    print("3. Guarda el archivo en esta carpeta con el nombre: productos_nuevos.json")
    print("4. Vuelve aquí y presiona ENTER")
    print()
    
    input("Presiona ENTER cuando hayas exportado el archivo productos_nuevos.json...")
    
    # Verificar si existe el archivo exportado
    export_file = "productos_nuevos.json"
    if not os.path.exists(export_file):
        print()
        print("❌ Error: No se encontró el archivo 'productos_nuevos.json'")
        print("   Por favor, exporta los productos desde el gestor HTML primero.")
        return False
    
    try:
        # Leer productos exportados
        with open(export_file, 'r', encoding='utf-8') as f:
            new_products = json.load(f)
        
        print()
        print(f"✅ Archivo leído correctamente: {len(new_products)} productos encontrados")
        
        # Convertir al formato esperado por el sistema
        converted_products = []
        for product in new_products:
            converted = {
                "sku": product.get("sku", ""),
                "description": product.get("name", ""),
                "brand": product.get("brand", ""),
                "category": product.get("category", ""),
                "additional_info": product.get("description", "")
            }
            converted_products.append(converted)
        
        # Hacer backup del archivo anterior
        backup_file = f"products_parsed_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        if os.path.exists("products_parsed.json"):
            with open("products_parsed.json", 'r', encoding='utf-8') as f:
                old_data = json.load(f)
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(old_data, f, ensure_ascii=False, indent=2)
            print(f"💾 Backup creado: {backup_file} ({len(old_data)} productos)")
        
        # Guardar nuevos productos
        with open("products_parsed.json", 'w', encoding='utf-8') as f:
            json.dump(converted_products, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Archivo actualizado: products_parsed.json ({len(converted_products)} productos)")
        print()
        print("=" * 70)
        print("✨ SINCRONIZACIÓN COMPLETADA")
        print("=" * 70)
        print()
        print(f"📊 Resumen:")
        print(f"   - Productos anteriores: 350")
        print(f"   - Productos nuevos: {len(converted_products)}")
        print(f"   - Diferencia: +{len(converted_products) - 350}")
        print()
        print("🔄 Ahora el sistema procesará los {0} productos nuevos".format(len(converted_products)))
        print()
        print("💡 Próximos pasos:")
        print("   1. El sistema detectará automáticamente los nuevos productos")
        print("   2. Comenzará a buscar imágenes para todos ellos")
        print("   3. Puedes monitorear el progreso en el dashboard")
        print()
        
        return True
        
    except Exception as e:
        print()
        print(f"❌ Error al procesar el archivo: {e}")
        return False

def quick_sync():
    """
    Sincronización rápida si el archivo ya está exportado
    """
    export_file = "productos_nuevos.json"
    
    if not os.path.exists(export_file):
        print("❌ No se encontró 'productos_nuevos.json'")
        print()
        print("Por favor:")
        print("1. Abre product_manager.html en tu navegador")
        print("2. Haz clic en '📤 Exportar JSON'")
        print("3. Guarda como 'productos_nuevos.json' en esta carpeta")
        print("4. Ejecuta este script de nuevo")
        return
    
    try:
        with open(export_file, 'r', encoding='utf-8') as f:
            new_products = json.load(f)
        
        # Convertir formato
        converted_products = []
        for product in new_products:
            converted = {
                "sku": product.get("sku", ""),
                "description": product.get("name", ""),
                "brand": product.get("brand", ""),
                "category": product.get("category", ""),
                "additional_info": product.get("description", "")
            }
            converted_products.append(converted)
        
        # Backup
        if os.path.exists("products_parsed.json"):
            backup_file = f"products_parsed_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open("products_parsed.json", 'r', encoding='utf-8') as f:
                old_data = json.load(f)
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(old_data, f, ensure_ascii=False, indent=2)
        
        # Guardar
        with open("products_parsed.json", 'w', encoding='utf-8') as f:
            json.dump(converted_products, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Sincronización completada: {len(converted_products)} productos")
        print(f"💾 Backup creado: {backup_file}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        quick_sync()
    else:
        sync_products_from_browser()
