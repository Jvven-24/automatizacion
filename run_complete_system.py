"""
Script principal para ejecutar el sistema completo de automatización
Ejecuta todos los procesos en el orden correcto
"""
import subprocess
import sys
import time
import json
from pathlib import Path

def print_header(message):
    """Imprime un encabezado formateado"""
    print("\n" + "="*70)
    print(f"  {message}")
    print("="*70 + "\n")

def run_script(script_name, description):
    """Ejecuta un script de Python y muestra el resultado"""
    print(f"▶ Ejecutando: {description}")
    print(f"  Script: {script_name}")
    print("-" * 70)
    
    try:
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.stdout:
            print(result.stdout)
        
        if result.returncode != 0:
            print(f"⚠ ADVERTENCIA: El script terminó con código {result.returncode}")
            if result.stderr:
                print(f"Error: {result.stderr}")
            return False
        else:
            print(f"✓ Completado exitosamente\n")
            return True
            
    except Exception as e:
        print(f"✗ ERROR al ejecutar {script_name}: {str(e)}\n")
        return False

def check_files():
    """Verifica que los archivos necesarios existan"""
    print_header("VERIFICACIÓN DE ARCHIVOS")
    
    required_files = [
        'products_parsed.json',
        'main.py',
        'search_worker.py',
        'api_server.py'
    ]
    
    all_exist = True
    for file in required_files:
        if Path(file).exists():
            print(f"✓ {file}")
        else:
            print(f"✗ {file} - NO ENCONTRADO")
            all_exist = False
    
    return all_exist

def show_product_stats():
    """Muestra estadísticas de los productos"""
    try:
        with open('products_parsed.json', 'r', encoding='utf-8') as f:
            products = json.load(f)
        
        print_header("ESTADÍSTICAS DE PRODUCTOS")
        print(f"Total de productos: {len(products)}")
        
        # Contar por categorías
        tags = {}
        for p in products:
            tag = p.get('tag', 'Sin categoría')
            if tag:
                tags[tag] = tags.get(tag, 0) + 1
        
        print("\nProductos por categoría:")
        for tag, count in sorted(tags.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {tag}: {count}")
        
        return True
    except Exception as e:
        print(f"Error al leer productos: {e}")
        return False

def main():
    """Función principal"""
    print_header("SISTEMA DE AUTOMATIZACIÓN - EJECUCIÓN COMPLETA")
    print("Este script ejecutará todo el sistema de automatización")
    print("incluyendo la búsqueda y descarga de imágenes de productos.\n")
    
    # Verificar archivos
    if not check_files():
        print("\n⚠ Faltan archivos necesarios. Por favor verifica la instalación.")
        return
    
    # Mostrar estadísticas
    if not show_product_stats():
        return
    
    # Confirmar ejecución
    print("\n" + "-"*70)
    print("¿Deseas continuar con la ejecución completa?")
    print("Esto iniciará:")
    print("  1. El servidor API (puerto 5000)")
    print("  2. Los workers de búsqueda")
    print("  3. El proceso principal de descarga")
    print("-"*70)
    
    response = input("\nPresiona ENTER para continuar o Ctrl+C para cancelar: ")
    
    # Ejecutar el sistema principal
    print_header("INICIANDO SISTEMA PRINCIPAL")
    print("El sistema se está iniciando...")
    print("Puedes monitorear el progreso en:")
    print("  • API Server: http://localhost:5000")
    print("  • Logs: notifications_log.json")
    print("  • Estado: curation_status.json")
    print("\nPresiona Ctrl+C para detener el sistema\n")
    
    try:
        # Ejecutar main.py que inicia todo el sistema
        subprocess.run([sys.executable, 'main.py'])
    except KeyboardInterrupt:
        print("\n\n" + "="*70)
        print("  SISTEMA DETENIDO POR EL USUARIO")
        print("="*70)
        print("\nPara ver los resultados:")
        print("  • Imágenes descargadas: carpeta 'banco_imagenes'")
        print("  • Imágenes rechazadas: carpeta 'rejected'")
        print("  • Estado de curación: curation_status.json")
        print("  • Exportaciones: carpeta 'exports'")
    except Exception as e:
        print(f"\n✗ Error al ejecutar el sistema: {e}")

if __name__ == "__main__":
    main()
