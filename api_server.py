"""
API REST para acceder a los datos de productos e imágenes
Endpoints disponibles:
- GET /api/products - Lista todos los productos
- GET /api/products/{sku} - Obtiene un producto específico
- GET /api/products/status/{status} - Filtra productos por estado
- GET /api/statistics - Obtiene estadísticas generales
- GET /api/image/{sku} - Obtiene la imagen de un producto
- POST /api/export - Exporta datos en formato especificado
"""
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import os
import json
import sys
print("--- API SERVER VERSION 999 ---", flush=True)
from datetime import datetime
import base64

import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Habilitar CORS para acceso desde cualquier origen

# Configuración
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products_parsed.json")
CURATION_STATUS_FILE = os.path.join(BASE_DIR, "curation_status.json")
CURATION_LOCK_FILE = os.path.join(BASE_DIR, "curation_status.json.lock")
IMAGES_DIR = os.path.join(BASE_DIR, "banco_imagenes")

from data_exporter import DataExporter
exporter = DataExporter()

def load_products():
    """Carga productos enriquecidos usando DataExporter"""
    return exporter.get_enriched_products()

# Importar fcntl para Unix o usar un simple archivo .lock para Windows
def acquire_lock():
    """Adquiere un bloqueo simple usando un archivo"""
    import time
    max_retries = 10
    for i in range(max_retries):
        try:
            if not os.path.exists(CURATION_LOCK_FILE):
                with open(CURATION_LOCK_FILE, 'w') as f:
                    f.write(str(os.getpid()))
                return True
        except:
            pass
        time.sleep(0.5)
    return False

def release_lock():
    """Libera el bloqueo"""
    try:
        if os.path.exists(CURATION_LOCK_FILE):
            os.remove(CURATION_LOCK_FILE)
    except:
        pass

def save_curation_status(status):
    """Guarda el estado de curación de forma segura con fusión"""
    if acquire_lock():
        try:
            # Fusión con datos existentes
            current = {}
            if os.path.exists(CURATION_STATUS_FILE):
                try:
                    with open(CURATION_STATUS_FILE, 'r', encoding='utf-8') as f:
                        current = json.load(f)
                except:
                    pass
            
            # Actualizar lo que viene de la API
            current.update(status)
            
            with open(CURATION_STATUS_FILE, 'w', encoding='utf-8') as f:
                json.dump(current, f, ensure_ascii=False, indent=2)
            return True
        finally:
            release_lock()
    else:
        logger.error("No se pudo adquirir el bloqueo para guardar curation_status.json")
        return False

def load_curation_status():
    """Carga el estado de curación de forma robusta"""
    if not os.path.exists(CURATION_STATUS_FILE):
        return {}
        
    try:
        with open(CURATION_STATUS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error al cargar {CURATION_STATUS_FILE}: {e}")
        return {}


@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de health check"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })


@app.route('/')
def serve_product_manager():
    """Sirve el gestor de productos como página principal"""
    manager_path = os.path.abspath(os.path.join(BASE_DIR, 'web-catalog', 'product-manager.html'))
    logger.info(f"Serving product manager from: {manager_path}")
    if os.path.exists(manager_path):
        return send_file(manager_path)
    return f"Error: product-manager.html no encontrado en {manager_path}", 404

@app.route('/dashboard')
def serve_dashboard():
    """Sirve el dashboard de estadísticas"""
    dashboard_path = os.path.abspath(os.path.join(BASE_DIR, 'web-catalog', 'dashboard.html'))
    logger.info(f"Serving dashboard from: {dashboard_path}")
    if os.path.exists(dashboard_path):
        return send_file(dashboard_path)
    return f"Error: dashboard.html no encontrado en {dashboard_path}", 404

@app.route('/api/products', methods=['GET'])
def get_all_products():
    """
    Obtiene todos los productos
    Query params:
    - limit: Número máximo de resultados (default: todos)
    - offset: Offset para paginación (default: 0)
    - sort_by: Campo para ordenar (quality_score, sku, description)
    - order: asc o desc (default: desc)
    """
    try:
        products = load_products()
        
        # Filtros opcionales
        limit = request.args.get('limit', type=int)
        offset = request.args.get('offset', default=0, type=int)
        sort_by = request.args.get('sort_by', default='quality_score')
        order = request.args.get('order', default='desc')
        
        # Ordenar
        reverse = (order == 'desc')
        if sort_by in ['quality_score', 'sku', 'description']:
            products.sort(key=lambda x: x.get(sort_by, 0), reverse=reverse)
        
        # Paginación
        total = len(products)
        if limit:
            products = products[offset:offset + limit]
        else:
            products = products[offset:]
        
        return jsonify({
            "success": True,
            "total": total,
            "count": len(products),
            "offset": offset,
            "data": products
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/products/<sku>', methods=['GET'])
def get_product_by_sku(sku):
    """Obtiene un producto específico por SKU"""
    try:
        products = load_products()
        product = next((p for p in products if p['sku'] == sku), None)
        
        if product:
            return jsonify({
                "success": True,
                "data": product
            })
        else:
            return jsonify({
                "success": False,
                "error": f"Product with SKU {sku} not found"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/products/status/<status>', methods=['GET'])
def get_products_by_status(status):
    """
    Filtra productos por estado de imagen
    Estados válidos: EXCELLENT, OK, WARNING, REJECTED, PENDING
    """
    try:
        valid_statuses = ['EXCELLENT', 'OK', 'WARNING', 'REJECTED', 'PENDING']
        status = status.upper()
        
        if status not in valid_statuses:
            return jsonify({
                "success": False,
                "error": f"Invalid status. Valid statuses: {', '.join(valid_statuses)}"
            }), 400
        
        products = load_products()
        filtered = [p for p in products if p.get('image_status') == status]
        
        return jsonify({
            "success": True,
            "status": status,
            "count": len(filtered),
            "data": filtered
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/products/tag/<tag>', methods=['GET'])
def get_products_by_tag(tag):
    """Filtra productos por tag"""
    try:
        products = load_products()
        filtered = [p for p in products if p.get('tag', '').lower() == tag.lower()]
        
        return jsonify({
            "success": True,
            "tag": tag,
            "count": len(filtered),
            "data": filtered
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Obtiene estadísticas generales del sistema"""
    try:
        products = load_products()
        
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
        max_score = max(scores) if scores else 0
        min_score = min(scores) if scores else 0
        
        # Productos por tag
        tags_count = {}
        for p in products:
            tag = p.get('tag', 'Unknown')
            tags_count[tag] = tags_count.get(tag, 0) + 1
        
        # Top 10 mejores productos
        top_products = sorted(
            [p for p in products if p['quality_score'] > 0],
            key=lambda x: x['quality_score'],
            reverse=True
        )[:10]
        
        return jsonify({
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "statistics": {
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
                "quality_scores": {
                    "average": round(avg_score, 2),
                    "max": round(max_score, 2),
                    "min": round(min_score, 2)
                },
                "products_by_tag": tags_count,
                "top_products": [
                    {
                        "sku": p['sku'],
                        "description": p['description'],
                        "quality_score": p['quality_score']
                    }
                    for p in top_products
                ]
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/image/<sku>', methods=['GET'])
def get_product_image(sku):
    """
    Obtiene la imagen de un producto
    Query params:
    - format: 'file' (default) o 'base64'
    """
    try:
        products = load_products()
        product = next((p for p in products if p['sku'] == sku), None)
        
        if not product:
            return jsonify({
                "success": False,
                "error": f"Product with SKU {sku} not found"
            }), 404
        
        image_path = product.get('image_path')
        if not image_path or not os.path.exists(image_path):
            return jsonify({
                "success": False,
                "error": "Image not found for this product"
            }), 404
        
        format_type = request.args.get('format', 'file')
        
        if format_type == 'base64':
            # Retornar imagen en base64
            with open(image_path, 'rb') as img_file:
                img_data = base64.b64encode(img_file.read()).decode('utf-8')
            
            return jsonify({
                "success": True,
                "sku": sku,
                "filename": product.get('image_filename'),
                "image_base64": img_data
            })
        else:
            # Retornar archivo de imagen
            return send_file(image_path, mimetype='image/jpeg')
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/export', methods=['POST'])
def export_data():
    """
    Exporta datos en el formato especificado
    Body JSON:
    {
        "format": "json" | "csv" | "excel" | "statistics" | "all",
        "include_images": false (solo para JSON)
    }
    """
    try:
        data = request.get_json() or {}
        export_format = data.get('format', 'json')
        include_images = data.get('include_images', False)
        
        result = {}
        
        if export_format == 'json':
            filepath = exporter.export_to_json(include_base64_images=include_images)
            result['json'] = filepath
        elif export_format == 'csv':
            filepath = exporter.export_to_csv()
            result['csv'] = filepath
        elif export_format == 'excel':
            filepath = exporter.export_to_excel()
            result['excel'] = filepath
        elif export_format == 'statistics':
            filepath = exporter.export_statistics()
            result['statistics'] = filepath
        elif export_format == 'all':
            result = exporter.export_all()
        else:
            return jsonify({
                "success": False,
                "error": "Invalid format. Valid formats: json, csv, excel, statistics, all"
            }), 400
        
        return jsonify({
            "success": True,
            "format": export_format,
            "files": result
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/search', methods=['GET'])
def search_products():
    """
    Busca productos por texto
    Query params:
    - q: Texto de búsqueda
    - fields: Campos donde buscar (sku,description,tag) separados por coma
    """
    try:
        query = request.args.get('q', '').lower()
        fields = request.args.get('fields', 'sku,description,tag').split(',')
        
        if not query:
            return jsonify({
                "success": False,
                "error": "Query parameter 'q' is required"
            }), 400
        
        products = load_products()
        results = []
        
        for product in products:
            match = False
            for field in fields:
                field = field.strip()
                if field in product and query in str(product[field]).lower():
                    match = True
                    break
            
            if match:
                results.append(product)
        
        return jsonify({
            "success": True,
            "query": query,
            "count": len(results),
            "data": results
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/products/<sku>/delete-image', methods=['DELETE'])
def delete_product_image(sku):
    """
    Elimina la imagen de un producto y marca como SKIP (no buscar más)
    """
    try:
        import shutil
        
        # Cargar estado de curación
        curation_status = load_curation_status()
        
        if sku not in curation_status:
            return jsonify({
                "success": False,
                "error": f"Product with SKU {sku} not found in curation status"
            }), 404
        
        product_status = curation_status[sku]
        image_path = product_status.get('image_path')
        filename = product_status.get('filename') or product_status.get('image_filename')
        
        # Si no hay image_path pero hay filename, construir la ruta
        if not image_path and filename:
            image_path = os.path.join(IMAGES_DIR, filename)
        
        # Eliminar imagen si existe
        if image_path and os.path.exists(image_path):
            # Mover a carpeta rejected con timestamp
            rejected_dir = os.path.join(BASE_DIR, 'rejected')
            os.makedirs(rejected_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename_only = os.path.basename(image_path)
            name, ext = os.path.splitext(filename_only)
            rejected_path = os.path.join(rejected_dir, f"{name}_manual_{timestamp}{ext}")
            
            try:
                shutil.move(image_path, rejected_path)
                logger.info(f"✅ Imagen movida a rejected: {rejected_path}")
            except Exception as e:
                logger.error(f"❌ Error al mover imagen: {e}")
                # Si falla el movimiento, intentamos eliminar
                try:
                    os.remove(image_path)
                except:
                    pass
        
        # Actualizar estado de curación - MARCAR COMO SKIP (no buscar más)
        curation_status[sku] = {
            'status': 'SKIP',
            'quality_score': 0,
            'image_path': None,
            'image_filename': None,
            'filename': '', 
            'last_updated': datetime.now().isoformat(),
            'retry_count': 999,  # Número alto para evitar reintentos
            'manual_skip': True,
            'skip_reason': 'Eliminada manualmente por el usuario - No buscar más imágenes'
        }
        
        # Guardar estado actualizado de forma segura
        if save_curation_status(curation_status):
            return jsonify({
                "success": True,
                "message": f"Image deleted for SKU {sku}. Product marked as SKIP.",
                "sku": sku
            })
        else:
            return jsonify({
                "success": False,
                "error": "Could not save status file (lock contention)"
            }), 503
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500



@app.route('/api/products/<sku>/retry', methods=['POST'])
def retry_product_image(sku):
    """
    Marca un producto para reintento de búsqueda de imagen
    """
    try:
        # Cargar estado de curación
        curation_status = load_curation_status()
        
        if sku not in curation_status:
            return jsonify({
                "success": False,
                "error": f"Product with SKU {sku} not found in curation status"
            }), 404
        
        product_status = curation_status[sku]
        
        # Actualizar estado para forzar reintento
        curation_status[sku] = {
            'status': 'PENDING',
            'quality_score': product_status.get('quality_score', 0),
            'image_path': product_status.get('image_path'),
            'image_filename': product_status.get('image_filename'),
            'last_updated': datetime.now().isoformat(),
            'retry_count': 0,  # Resetear contador de reintentos
            'force_retry': True,
            'retry_reason': 'Reintento manual solicitado por el usuario'
        }
        
        # Guardar estado actualizado
        with open(CURATION_STATUS_FILE, 'w', encoding='utf-8') as f:
            json.dump(curation_status, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            "success": True,
            "message": f"Product SKU {sku} marked for retry. System will search for a new image.",
            "sku": sku
        })
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500



@app.route('/api/products/<sku>/approve', methods=['POST'])
def approve_product(sku):
    """Aprobar manualmente una imagen"""
    try:
        curation_status = load_curation_status()
        if sku not in curation_status:
            curation_status[sku] = {}
            
        curation_status[sku]['status'] = 'EXCELLENT'
        curation_status[sku]['manual_approval'] = True
        curation_status[sku]['last_updated'] = datetime.now().isoformat()
        curation_status[sku]['timestamp'] = datetime.now().timestamp()
        
        if save_curation_status(curation_status):
            logger.info(f"✅ Producto {sku} aprobado manualmente")
            return jsonify({"success": True, "message": f"Product {sku} approved"})
        return jsonify({"success": False, "error": "Could not save status"}), 503
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/products/<sku>/reject', methods=['POST'])
def reject_product(sku):
    """Rechazar manualmente una imagen"""
    try:
        curation_status = load_curation_status()
        if sku not in curation_status:
            curation_status[sku] = {}
            
        curation_status[sku]['status'] = 'REJECTED'
        curation_status[sku]['manual_rejection'] = True
        curation_status[sku]['reason'] = "Rechazo manual del usuario"
        curation_status[sku]['last_updated'] = datetime.now().isoformat()
        curation_status[sku]['timestamp'] = datetime.now().timestamp()
        
        if save_curation_status(curation_status):
            logger.info(f"❌ Producto {sku} rechazado manualmente")
            return jsonify({"success": True, "message": f"Product {sku} rejected"})
        return jsonify({"success": False, "error": "Could not save status"}), 503
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/docs', methods=['GET'])
def get_api_docs():
    """Documentación de la API"""
    docs = {
        "title": "Products & Images API",
        "version": "1.0.0",
        "description": "API REST para acceder a datos de productos e imágenes curadas",
        "endpoints": [
            {
                "path": "/api/health",
                "method": "GET",
                "description": "Health check del servicio"
            },
            {
                "path": "/api/products",
                "method": "GET",
                "description": "Lista todos los productos",
                "query_params": {
                    "limit": "Número máximo de resultados",
                    "offset": "Offset para paginación",
                    "sort_by": "Campo para ordenar (quality_score, sku, description)",
                    "order": "asc o desc"
                }
            },
            {
                "path": "/api/products/{sku}",
                "method": "GET",
                "description": "Obtiene un producto específico por SKU"
            },
            {
                "path": "/api/products/status/{status}",
                "method": "GET",
                "description": "Filtra productos por estado (EXCELLENT, OK, WARNING, REJECTED, PENDING)"
            },
            {
                "path": "/api/products/tag/{tag}",
                "method": "GET",
                "description": "Filtra productos por tag"
            },
            {
                "path": "/api/statistics",
                "method": "GET",
                "description": "Obtiene estadísticas generales del sistema"
            },
            {
                "path": "/api/image/{sku}",
                "method": "GET",
                "description": "Obtiene la imagen de un producto",
                "query_params": {
                    "format": "file (default) o base64"
                }
            },
            {
                "path": "/api/export",
                "method": "POST",
                "description": "Exporta datos en formato especificado",
                "body": {
                    "format": "json | csv | excel | statistics | all",
                    "include_images": "boolean (solo para JSON)"
                }
            },
            {
                "path": "/api/search",
                "method": "GET",
                "description": "Busca productos por texto",
                "query_params": {
                    "q": "Texto de búsqueda (requerido)",
                    "fields": "Campos donde buscar (sku,description,tag)"
                }
            }
        ]
    }
    
    return jsonify(docs)


@app.route('/api/products/<sku>/status', methods=['PUT'])
def update_product_status(sku):
    """
    Actualiza el estado de un producto
    Body: {"status": "APPROVED" | "REJECTED", "reason": "optional reason"}
    """
    try:
        data = request.get_json()
        new_status = data.get('status')
        reason = data.get('reason', '')
        
        if new_status not in ['APPROVED', 'REJECTED', 'EXCELLENT', 'OK', 'WARNING', 'PENDING']:
            return jsonify({
                "success": False,
                "error": "Estado inválido. Debe ser APPROVED, REJECTED, EXCELLENT, OK, WARNING o PENDING"
            }), 400
        
        # Cargar estado actual
        acquire_lock()
        try:
            curation_status = load_curation_status()
            
            if sku not in curation_status:
                release_lock()
                return jsonify({
                    "success": False,
                    "error": f"Producto {sku} no encontrado"
                }), 404
            
            # Actualizar estado
            old_status = curation_status[sku].get('status', 'UNKNOWN')
            curation_status[sku]['status'] = new_status
            curation_status[sku]['timestamp'] = datetime.now().timestamp()
            
            if reason:
                curation_status[sku]['reason'] = reason
            elif new_status == 'APPROVED':
                curation_status[sku]['reason'] = 'Aprobado manualmente por el usuario'
            elif new_status == 'REJECTED':
                curation_status[sku]['reason'] = 'Rechazado manualmente por el usuario'
            
            # Guardar cambios
            with open(CURATION_STATUS_FILE, 'w', encoding='utf-8') as f:
                json.dump(curation_status, f, ensure_ascii=False, indent=2)
            
            release_lock()
            
            logger.info(f"Estado de producto {sku} actualizado: {old_status} -> {new_status}")
            
            return jsonify({
                "success": True,
                "message": f"Estado actualizado de {old_status} a {new_status}",
                "product": {
                    "sku": sku,
                    "old_status": old_status,
                    "new_status": new_status,
                    "reason": curation_status[sku].get('reason', '')
                }
            })
            
        except Exception as e:
            release_lock()
            raise e
            
    except Exception as e:
        logger.error(f"Error al actualizar estado del producto {sku}: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


if __name__ == '__main__':
    print("🚀 Starting Products & Images API...")
    print("📚 API Documentation: http://localhost:5000/api/docs")
    print("💚 Health Check: http://localhost:5000/api/health")
    print("\n" + "="*50)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
