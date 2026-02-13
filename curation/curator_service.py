import os
import json
import time
import shutil
import sys
import threading
from .quality_verifiers import verify_image_quality
from .notification_service import notification_service
from .downloader import download_image_from_query
from .smart_retry import get_better_query
from .product_verifier import validate_product_for_search, validate_product_image

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES_DIR = os.path.join(BASE_DIR, "banco_imagenes")
REJECTED_DIR = os.path.join(BASE_DIR, "rejected")

# Usar archivo de productos principal
PRODUCTS_FILE = os.path.join(BASE_DIR, "products_parsed.json")
STATUS_FILE = os.path.join(BASE_DIR, "curation_status.json")

def load_products():
    if os.path.exists(PRODUCTS_FILE):
        with open(PRODUCTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def get_product_by_sku(sku, products):
    for p in products:
        if p['sku'] == sku:
            return p
    return None

def load_curation_status():
    if os.path.exists(STATUS_FILE):
        try:
            with open(STATUS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

# Lock file for synchronization with API
LOCK_FILE = STATUS_FILE + ".lock"

def acquire_lock():
    max_retries = 30
    for _ in range(max_retries):
        try:
            if not os.path.exists(LOCK_FILE):
                with open(LOCK_FILE, 'w') as f:
                    f.write(str(os.getpid()))
                return True
        except:
            pass
        time.sleep(0.5)
    return False

def release_lock():
    try:
        if os.path.exists(LOCK_FILE):
            os.remove(LOCK_FILE)
    except:
        pass

def save_curation_status(status_map):
    """Guarda el estado de forma segura con bloqueo y fusión de datos recientes"""
    if acquire_lock():
        try:
            # 1. Cargar la versión más reciente del disco por si la API cambió algo
            current_on_disk = {}
            if os.path.exists(STATUS_FILE):
                try:
                    with open(STATUS_FILE, 'r', encoding='utf-8') as f:
                        current_on_disk = json.load(f)
                except:
                    pass
            
            # 2. Respetar los estados 'SKIP' manuales que hayan entrado vía API
            for sku, data in current_on_disk.items():
                if data.get('status') == 'SKIP' and data.get('manual_skip'):
                    status_map[sku] = data
            
            # 3. Guardar el mapa resultante
            with open(STATUS_FILE, 'w', encoding='utf-8') as f:
                json.dump(status_map, f, indent=2, ensure_ascii=False)
        finally:
            release_lock()
    else:
        print(f"CRITICAL: No se pudo adquirir bloqueo para guardar status")

def trigger_retry(sku, current_status, product):
    """
    Attempts to download a better image.
    """
    attempt = current_status.get('retry_count', 0)
    if attempt >= 3:
        print(f"Max retries reached for {sku}")
        return False

    query = get_better_query(product, attempt + 1)
    
    # We define filename based on product description sanitization
    import re
    def sanitize(name): return re.sub(r'[<>:"/\\|?*]', '_', name)[:100]
    filename = f"{sku}_{sanitize(product['description'])}.jpg"
    filepath = os.path.join(IMAGES_DIR, filename)
    
    print(f"Retrying download for {sku} (Attempt {attempt+1}). Query: {query}")
    success = download_image_from_query(query, filepath)
    
    if success:
        # Update status to allow re-analysis
        return True
    
    return False

def check_all_products_processed(products, curation_map):
    """
    Check if all products have been processed (have a status in curation_map).
    Returns True if all products are processed, False otherwise.
    """
    total_products = len(products)
    processed_products = len(curation_map)
    
    # Check if all products have a status
    all_processed = processed_products >= total_products
    
    if all_processed:
        # Verify that all products have a final status (not just pending)
        for product in products:
            sku = product['sku']
            if sku not in curation_map or curation_map[sku].get('status') == 'PENDING':
                return False
    
    return all_processed

def main_loop():
    print("🚀 Starting Enhanced Curation Service with Multi-Level Quality Verification...")
    if not os.path.exists(REJECTED_DIR):
        os.makedirs(REJECTED_DIR)

    products = load_products()
    total_products = len(products)
    
    print(f"📊 Total products to process: {total_products}")
    
    # Contadores para estadísticas
    stats = {
        'excellent': 0,
        'ok': 0,
        'warning': 0,
        'rejected': 0,
        'processed': 0
    }

    while True:
        try:
            curation_map = load_curation_status()
            files = os.listdir(IMAGES_DIR)
            
            for file in files:
                if not file.lower().endswith(('.jpg', '.png', '.jpeg')):
                    continue
                
                sku = file.split('_')[0]
                product = get_product_by_sku(sku, products)
                
                # NUEVO: Validar que el producto tenga datos suficientes
                if product:
                    product_validation = validate_product_for_search(product)
                    
                    if product_validation['should_skip']:
                        # Producto sin datos suficientes - marcar como SKIP
                        if sku not in curation_map or curation_map[sku].get('status') != 'SKIP':
                            print(f"\n⏭️  SKU {sku}: {product_validation['reason']}")
                            print(f"   ℹ️  Este producto se dejará vacío (sin imagen)")
                            
                            curation_map[sku] = {
                                "filename": "",
                                "status": "SKIP",
                                "reason": product_validation['reason'],
                                "timestamp": time.time(),
                                "validation": product_validation
                            }
                            save_curation_status(curation_map)
                        
                        # Eliminar imagen si existe
                        file_path = os.path.join(IMAGES_DIR, file)
                        if os.path.exists(file_path):
                            os.remove(file_path)
                            print(f"   🗑️  Imagen eliminada: {file}")
                        
                        continue
                
                # El estado ya fue cargado al inicio del bucle while True (curation_map)
                # Solo recargamos si queremos ser ultra-seguros, pero hacerlo por cada archivo es muy lento.
                # Mantendremos la versión cargada al inicio del ciclo para mayor rendimiento.

                # Obtener estado previo (ahora posiblemente actualizado por API)
                prev_status = None
                prev_score = 0
                if sku in curation_map:
                    entry = curation_map[sku]
                    prev_status = entry.get('status')
                    prev_score = entry.get('metrics', {}).get('total', 0)
                    
                    # Si está marcado como SKIP (eliminado manualmente o por API), no procesar
                    if entry.get('status') == 'SKIP' or entry.get('manual_skip'):
                        # Eliminar imagen si existe
                        file_path = os.path.join(IMAGES_DIR, file)
                        if os.path.exists(file_path):
                            try:
                                os.remove(file_path)
                                print(f"   🚫 Producto SKU {sku} marcado como SKIP - Imagen eliminada")
                            except:
                                pass
                        continue
                    
                    # Si ya es EXCELLENT, no procesar de nuevo
                    if entry['status'] == 'EXCELLENT':
                        continue
                    
                    # Si ya tiene un estado final (OK, WARNING, REJECTED) y es el mismo archivo, continuar
                    # Solo re-procesar si el estado es PENDING o si el archivo cambió
                    if entry.get('status') in ['OK', 'WARNING', 'REJECTED'] and entry.get('filename') == file:
                        continue
                
                file_path = os.path.join(IMAGES_DIR, file)
                
                print(f"\n{'='*60}")
                print(f"🔍 Analyzing {file}...")
                
                # NUEVO: Validar imagen con el verificador de productos
                image_validation = None
                if product and product_validation.get('is_valid'):
                    # Agregar marca al producto para validación
                    product_with_brand = product.copy()
                    product_with_brand['brand'] = product_validation.get('brand')
                    product_with_brand['model'] = product_validation.get('model')
                    
                    image_validation = validate_product_image(file_path, product_with_brand)
                    
                    # Si la imagen no es válida (múltiples objetos o marca incorrecta)
                    if not image_validation['is_valid']:
                        print(f"\n❌ IMAGEN RECHAZADA:")
                        for reason in image_validation['reasons']:
                            print(f"   {reason}")
                        
                        # Mantener imagen en banco_imagenes para que el dashboard la muestre en tiempo real
                        # shutil.move(file_path, rejected_path) 
                        print(f"   ⚠️  Imagen mantenida en banco_imagenes para revisión manual (Status: REJECTED)")
                        
                        curation_map[sku] = {
                            "filename": file,
                            "status": "REJECTED",
                            "reason": " | ".join(image_validation['reasons']),
                            "timestamp": time.time(),
                            "image_validation": image_validation,
                            "retry_count": curation_map.get(sku, {}).get('retry_count', 0)
                        }
                        save_curation_status(curation_map)
                        
                        # Intentar buscar mejor imagen
                        if product:
                            print(f"   🔄 Buscando imagen correcta...")
                            trigger_retry(sku, curation_map[sku], product)
                        
                        continue
                
                # VERIFICACIÓN DE CALIDAD (solo si pasó validación de producto)
                result = verify_image_quality(file_path)
                
                current_score = result.get('score', {}).get('total', 0)
                status = result['status']
                
                print(f"📊 Quality Score: {current_score}/100")
                print(f"✅ Status: {status}")
                print(f"📝 Reason: {result['reason']}")
                
                # Mostrar validación de imagen si existe
                if image_validation:
                    print(f"\n🔍 Validación de Producto:")
                    print(f"   • Marca detectada: {'✅' if image_validation['brand_detected'] else '❌'}")
                    print(f"   • Objeto único: {'✅' if not image_validation['multiple_objects'] else '❌'}")
                    print(f"   • Confianza: {image_validation['confidence']}%")
                    
                    if image_validation['warnings']:
                        print(f"   ⚠️  Advertencias:")
                        for warning in image_validation['warnings']:
                            print(f"      - {warning}")
                
                # Mostrar métricas detalladas
                if 'score' in result:
                    print(f"\n📈 Detailed Scores:")
                    for metric, value in result['score'].items():
                        if metric != 'total':
                            print(f"   - {metric}: {value}/100")
                
                # Update map
                prev_retry_count = curation_map.get(sku, {}).get('retry_count', 0)
                
                curation_map[sku] = {
                    "filename": file,
                    "status": status,
                    "reason": result['reason'],
                    "metrics": result.get('score', {}),
                    "detailed_metrics": result.get('metrics', {}),
                    "image_validation": image_validation,
                    "product_validation": product_validation if product else None,
                    "timestamp": time.time(),
                    "retry_count": prev_retry_count
                }
                
                # NUEVO: Notificaciones basadas en el resultado
                if status == 'EXCELLENT':
                    stats['excellent'] += 1
                    if product:
                        notification_service.notify_excellent_match(
                            sku, current_score, product['description']
                        )
                    print(f"🎯 EXCELLENT MATCH! This is the optimal product image!")
                
                elif status == 'OK':
                    stats['ok'] += 1
                    # Si mejoró desde WARNING o REJECTED
                    if prev_status in ['WARNING', 'REJECTED'] and product:
                        notification_service.notify_better_image_found(
                            sku, prev_score, current_score, product['description']
                        )
                        print(f"✨ IMPROVED! Score increased from {prev_score:.1f} to {current_score:.1f}")
                
                elif status == 'WARNING':
                    stats['warning'] += 1
                    print(f"⚠️  WARNING: Image quality is acceptable but could be better")
                    
                    # NO MOVER IMAGEN, dejarla en banco_imagenes para que el usuario la vea
                    # Trigger Retry en paralelo si es necesario
                    if product and prev_retry_count < 3:
                        if trigger_retry(sku, curation_map[sku], product):
                            curation_map[sku]['retry_count'] += 1
                
                elif status == 'REJECTED':
                    stats['rejected'] += 1
                    print(f"❌ REJECTED: Image quality is too low")
                    
                    # NO MOVER IMAGEN, dejarla en banco_imagenes para que el usuario la vea
                    # Trigger Retry en paralelo si es necesario
                    if product and prev_retry_count < 3:
                        if trigger_retry(sku, curation_map[sku], product):
                            curation_map[sku]['retry_count'] += 1
                    else:
                        print(f"⚠️  Max retries reached for SKU {sku}")
                
                stats['processed'] += 1
                save_curation_status(curation_map)
                
                # Mostrar estadísticas cada 10 imágenes
                if stats['processed'] % 10 == 0:
                    print(f"\n📊 Processing Statistics:")
                    print(f"   Total Processed: {stats['processed']}")
                    print(f"   Excellent: {stats['excellent']}")
                    print(f"   OK: {stats['ok']}")
                    print(f"   Warning: {stats['warning']}")
                    print(f"   Rejected: {stats['rejected']}")
            
            # Check if all products have been processed
            curation_map = load_curation_status()
            if check_all_products_processed(products, curation_map):
                print(f"\n{'='*60}")
                print(f"🎉 ALL PRODUCTS HAVE BEEN PROCESSED!")
                print(f"{'='*60}")
                print(f"\n📊 Final Statistics:")
                print(f"   Total Products: {total_products}")
                print(f"   Processed: {len(curation_map)}")
                print(f"   Excellent: {stats['excellent']}")
                print(f"   OK: {stats['ok']}")
                print(f"   Warning: {stats['warning']}")
                print(f"   Rejected: {stats['rejected']}")
                print(f"\n✅ The curation process is complete!")
                print(f"📄 You can now review the results in the HTML dashboard.")
                print(f"🛑 The system will now stop automatically.\n")
                
                # Send final completion notification
                notification_service.notify_all_processing_complete(
                    total_products,
                    stats['excellent'],
                    stats['ok'],
                    stats['warning'],
                    stats['rejected']
                )
                
                # Exit the loop gracefully
                break
            
            # Notificar al completar un ciclo
            if stats['processed'] > 0:
                notification_service.notify_processing_complete(
                    stats['processed'],
                    stats['excellent'],
                    stats['ok'],
                    stats['rejected']
                )
            
            print(f"\n⏸️  Waiting 5 seconds before next scan...")
            time.sleep(5)
            
        except Exception as e:
            print(f"❌ Error in curation loop: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(5)

if __name__ == "__main__":
    main_loop()
