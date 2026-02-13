# 🎯 Sistema de Curación de Imágenes de Productos

Sistema avanzado de curación automática de imágenes de productos con verificación de calidad multi-nivel, notificaciones en tiempo real y API REST.

## ✨ Características Principales

### 🔍 Verificación de Calidad Multi-Nivel
El sistema evalúa cada imagen con **7 verificadores independientes**:

1. **Resolución** - Evalúa el tamaño y calidad de píxeles
2. **Nitidez** - Detecta imágenes borrosas usando análisis Laplacian
3. **Fondo Blanco** - Verifica que el producto tenga fondo blanco limpio
4. **Brillo** - Analiza la iluminación óptima
5. **Contraste** - Evalúa la definición del producto
6. **Aspect Ratio** - Verifica proporciones adecuadas
7. **Tamaño de Archivo** - Optimiza el balance calidad/tamaño

Cada verificador asigna un puntaje de 0-100, y el sistema calcula un **puntaje total ponderado** para determinar la calidad final.

### 📊 Clasificación de Imágenes

- **EXCELLENT** (≥85 puntos) - ✅ Producto óptimo, 100% match
- **OK** (70-84 puntos) - ✅ Calidad aceptable
- **WARNING** (50-69 puntos) - ⚠️ Calidad mejorable, se busca mejor imagen
- **REJECTED** (<50 puntos) - ❌ Calidad insuficiente, se rechaza y busca otra

### 🔔 Sistema de Notificaciones

El sistema envía notificaciones del sistema cuando:
- ✨ Se encuentra una imagen mejor que la actual
- 🎯 Se encuentra un match excelente (>85%)
- ❌ Se rechaza una imagen por baja calidad
- 🔄 Se intenta buscar una mejor imagen
- ✅ Se completa un ciclo de procesamiento

### 📦 Exportación de Datos

Exporta los datos en múltiples formatos:
- **JSON** - Con opción de incluir imágenes en base64
- **CSV** - Para análisis en Excel/Google Sheets
- **Excel** - Con formato y colores por estado
- **Estadísticas** - Resumen completo del procesamiento

### 🌐 API REST

API completa para acceder a los datos:

```
GET  /api/products              - Lista todos los productos
GET  /api/products/{sku}        - Producto específico
GET  /api/products/status/{status} - Filtrar por estado
GET  /api/products/tag/{tag}    - Filtrar por categoría
GET  /api/statistics            - Estadísticas generales
GET  /api/image/{sku}           - Obtener imagen
POST /api/export                - Exportar datos
GET  /api/search?q=texto        - Buscar productos
GET  /api/docs                  - Documentación de la API
```

## 🚀 Instalación

### 1. Requisitos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### 2. Instalar Dependencias

```bash
# Dependencias requeridas
pip install flask flask-cors plyer duckduckgo-search requests Pillow

# Dependencias opcionales (recomendadas)
pip install opencv-python openpyxl
```

### 3. Verificar Instalación

```bash
python main.py check
```

## 📖 Uso

### Modo 1: Solo Curador (Procesamiento de Imágenes)

```bash
python main.py curator
```

Ejecuta el servicio de curación que:
- Analiza imágenes en `banco_imagenes/`
- Evalúa calidad con 7 verificadores
- Rechaza imágenes de baja calidad
- Busca automáticamente mejores imágenes
- Envía notificaciones en tiempo real

### Modo 2: Solo API (Servidor REST)

```bash
python main.py api
```

Inicia el servidor API en `http://localhost:5000`

Accede a:
- Documentación: http://localhost:5000/api/docs
- Estadísticas: http://localhost:5000/api/statistics
- Productos: http://localhost:5000/api/products

### Modo 3: Sistema Completo (Curador + API)

```bash
python main.py both
```

Ejecuta ambos servicios simultáneamente:
- Curador procesando imágenes en segundo plano
- API disponible para consultas en tiempo real

### Exportar Datos

```bash
# Exportar todo
python main.py export

# Exportar formato específico
python main.py export --format json
python main.py export --format csv
python main.py export --format excel
python main.py export --format statistics
```

Los archivos exportados se guardan en la carpeta `exports/`

### Ver Estadísticas

```bash
python main.py stats
```

Muestra:
- Total de productos procesados
- Distribución por estado (EXCELLENT, OK, WARNING, REJECTED, PENDING)
- Calidad promedio
- Top 5 mejores imágenes

## 📁 Estructura del Proyecto

```
automatizacion/
├── main.py                      # Script principal
├── api_server.py                # Servidor API REST
├── data_exporter.py             # Sistema de exportación
├── products_parsed.json         # Datos de productos
├── curation_status.json         # Estado de curación
├── banco_imagenes/              # Imágenes aprobadas
├── rejected/                    # Imágenes rechazadas
├── exports/                     # Archivos exportados
├── curation/
│   ├── curator_service.py       # Servicio principal de curación
│   ├── quality_verifiers.py     # Verificadores de calidad
│   ├── notification_service.py  # Sistema de notificaciones
│   ├── search_service.py        # Búsqueda de imágenes
│   ├── downloader.py            # Descarga de imágenes
│   └── smart_retry.py           # Reintentos inteligentes
└── notifications_log.json       # Historial de notificaciones
```

## 🔧 Configuración Avanzada

### Ajustar Umbrales de Calidad

Edita `curation/quality_verifiers.py` para modificar los umbrales:

```python
# Cambiar clasificación de calidad
if total_score >= 85:
    status = "EXCELLENT"
elif total_score >= 70:
    status = "OK"
elif total_score >= 50:
    status = "WARNING"
else:
    status = "REJECTED"
```

### Modificar Pesos de Verificadores

En `quality_verifiers.py`, clase `QualityScore.total_score()`:

```python
weights = {
    'resolution': 0.20,      # 20%
    'sharpness': 0.25,       # 25%
    'background': 0.20,      # 20%
    'brightness': 0.10,      # 10%
    'contrast': 0.10,        # 10%
    'aspect_ratio': 0.10,    # 10%
    'file_size': 0.05        # 5%
}
```

### Cambiar Puerto de la API

En `api_server.py`:

```python
app.run(host='0.0.0.0', port=5000, debug=True)  # Cambiar 5000 por otro puerto
```

## 📊 Ejemplos de Uso de la API

### Obtener todos los productos con calidad excelente

```bash
curl http://localhost:5000/api/products/status/EXCELLENT
```

### Buscar un producto específico

```bash
curl http://localhost:5000/api/products/4237
```

### Obtener estadísticas

```bash
curl http://localhost:5000/api/statistics
```

### Buscar productos por texto

```bash
curl "http://localhost:5000/api/search?q=abanico"
```

### Obtener imagen de un producto

```bash
# Como archivo
curl http://localhost:5000/api/image/4237 --output producto.jpg

# Como base64
curl "http://localhost:5000/api/image/4237?format=base64"
```

### Exportar datos vía API

```bash
curl -X POST http://localhost:5000/api/export \
  -H "Content-Type: application/json" \
  -d '{"format": "json", "include_images": false}'
```

## 🎯 Flujo de Trabajo del Sistema

1. **Descarga Inicial**: `generate_image_bank.py` descarga imágenes de productos
2. **Curación Automática**: El curador analiza cada imagen con 7 verificadores
3. **Clasificación**: Asigna estado (EXCELLENT/OK/WARNING/REJECTED)
4. **Notificaciones**: Alerta sobre hallazgos importantes
5. **Reintentos Inteligentes**: Busca mejores imágenes para WARNING/REJECTED
6. **Exportación**: Genera reportes en múltiples formatos
7. **API**: Permite acceso programático a los datos

## 🔔 Notificaciones

Las notificaciones se muestran como:
- **Notificaciones del sistema** (Windows/Mac/Linux)
- **Logs en consola** con emojis y colores
- **Historial en JSON** (`notifications_log.json`)

Tipos de notificaciones:
- ✨ Mejor imagen encontrada
- 🎯 Match excelente (>85%)
- ❌ Imagen rechazada
- 🔄 Reintento de búsqueda
- ✅ Procesamiento completado

## 📈 Métricas de Calidad

Cada imagen incluye métricas detalladas:

```json
{
  "sku": "4237",
  "quality_score": 87.5,
  "quality_metrics": {
    "resolution": 100,
    "sharpness": 85,
    "background": 90,
    "brightness": 95,
    "contrast": 80,
    "aspect_ratio": 100,
    "file_size": 85,
    "total": 87.5
  },
  "detailed_metrics": {
    "width": 1200,
    "height": 1200,
    "white_background_ratio": 0.85,
    "sharpness_laplacian": 450.2,
    "mean_brightness": 220.5,
    "contrast_std": 55.3
  }
}
```

## 🛠️ Solución de Problemas

### Error: "No image library available"
```bash
pip install Pillow opencv-python
```

### Error: "plyer not found"
```bash
pip install plyer
```

### Las notificaciones no aparecen
- Verifica que `plyer` esté instalado
- En Linux, puede requerir `libnotify`

### La API no inicia
```bash
pip install flask flask-cors
```

### Excel export no funciona
```bash
pip install openpyxl
```

## 📝 Notas Importantes

- El sistema procesa imágenes cada 5 segundos
- Máximo 3 reintentos por producto
- Las imágenes rechazadas se guardan en `rejected/` con timestamp
- El estado se guarda automáticamente en `curation_status.json`
- La API usa CORS habilitado para acceso desde cualquier origen

## 🚀 Próximas Mejoras

- [ ] Dashboard web interactivo
- [ ] Soporte para múltiples idiomas
- [ ] Machine Learning para detección de productos
- [ ] Integración con bases de datos
- [ ] Procesamiento por lotes paralelo
- [ ] Webhooks para notificaciones

## 📄 Licencia

Este proyecto es de uso interno.

## 👨‍💻 Soporte

Para problemas o preguntas, revisa:
1. Este README
2. La documentación de la API: http://localhost:5000/api/docs
3. Los logs en consola

---

**Desarrollado con ❤️ para automatización de catálogos de productos**
