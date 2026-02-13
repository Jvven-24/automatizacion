# 🚀 Sistema de Automatización de Productos

Sistema completo para automatizar la búsqueda, descarga y curación de imágenes de productos.

## 📊 Estado Actual

- **Total de productos**: 353 productos
- **Productos nuevos agregados**: 253
- **Productos omitidos (duplicados)**: 97

## 🎯 Características

✅ Búsqueda automática de imágenes en Google
✅ Validación avanzada de calidad de imágenes
✅ Detección de productos y marcas
✅ Sistema asíncrono con múltiples workers
✅ API REST para monitoreo en tiempo real
✅ Exportación a Excel y CSV
✅ Manejo de duplicados automático

## 📁 Estructura de Archivos

```
automatizacion/
├── products_parsed.json      # Base de datos de productos (353 productos)
├── products_list.txt          # Lista de productos en formato texto
├── main.py                    # Sistema principal
├── api_server.py              # Servidor API (puerto 5000)
├── search_worker.py           # Workers de búsqueda
├── add_new_products.py        # Script para agregar productos
├── run_complete_system.py     # Script de ejecución completa
├── banco_imagenes/            # Imágenes aprobadas
├── rejected/                  # Imágenes rechazadas
├── exports/                   # Exportaciones Excel/CSV
└── curation_status.json       # Estado de curación
```

## 🚀 Inicio Rápido

### Opción 1: Ejecución Completa (Recomendado)

```bash
python run_complete_system.py
```

Este script:
1. Verifica que todos los archivos estén presentes
2. Muestra estadísticas de productos
3. Inicia el sistema completo automáticamente

### Opción 2: Ejecución Manual

```bash
# 1. Activar entorno virtual
.venv\Scripts\activate

# 2. Ejecutar el sistema principal
python main.py
```

## 📝 Agregar Nuevos Productos

Para agregar productos desde una nueva lista:

1. Edita el archivo `add_new_products.py` con los nuevos productos
2. Ejecuta:
```bash
python add_new_products.py
```

El script automáticamente:
- ✅ Mantiene los productos existentes
- ✅ Agrega solo productos nuevos
- ✅ Omite duplicados basándose en SKU
- ✅ Actualiza `products_parsed.json` y `products_list.txt`

## 🔍 Monitoreo

### API REST
El servidor API corre en `http://localhost:5000` y proporciona:

- `GET /status` - Estado general del sistema
- `GET /products` - Lista de productos
- `GET /stats` - Estadísticas detalladas

### Archivos de Log
- `notifications_log.json` - Log de todas las notificaciones
- `curation_status.json` - Estado de curación de cada producto
- `web_extraction_log.json` - Log de extracción web

## 📊 Categorías de Productos

El sistema incluye productos en las siguientes categorías:

- **Abanicos** - Abanicos de pared, pedestal y techo
- **Aire acondicionados** - Aires acondicionados inverter y tradicionales
- **Lavadoras** - Lavadoras automáticas y semiautomáticas
- **Neveras** - Refrigeradores de diferentes capacidades
- **Estufas** - Estufas de gas y eléctricas
- **Microondas** - Hornos microondas
- **Congeladores** - Freezers horizontales y verticales
- **Licuadoras** - Licuadoras de diferentes marcas
- **Planchas** - Planchas de vapor
- **TV** - Televisores Smart y tradicionales
- **Extractores** - Extractores de grasa
- **Bebederos** - Dispensadores de agua
- **Bocinas** - Sistemas de audio
- **Y más...**

## ⚙️ Configuración

### Parámetros de Validación de Imágenes

El sistema valida las imágenes según:
- Tamaño mínimo: 400x400 píxeles
- Calidad mínima: 70%
- Detección de producto: Requerida
- Detección de marca: Opcional pero recomendada
- Fondo blanco: Preferido

### Workers de Búsqueda

Por defecto, el sistema usa 3 workers paralelos. Puedes ajustar esto en `main.py`:

```python
NUM_WORKERS = 3  # Ajusta según tu conexión
```

## 📤 Exportación de Datos

Para exportar los datos:

```bash
python data_exporter.py
```

Genera:
- `exports/productos_YYYYMMDD_HHMMSS.xlsx` - Archivo Excel
- `exports/productos_YYYYMMDD_HHMMSS.csv` - Archivo CSV

## 🛠️ Solución de Problemas

### El sistema no encuentra productos
- Verifica que `products_parsed.json` existe y tiene contenido
- Ejecuta `python add_new_products.py` para regenerar la base de datos

### Errores de conexión
- Verifica tu conexión a Internet
- Reduce el número de workers en `main.py`

### Imágenes rechazadas
- Revisa la carpeta `rejected/` para ver las imágenes descartadas
- Ajusta los parámetros de validación si es necesario

## 📋 Requisitos del Sistema

- Python 3.8+
- Conexión a Internet
- Espacio en disco para imágenes (recomendado: 2GB+)

## 🔄 Flujo de Trabajo

1. **Carga de productos** → Lee `products_parsed.json`
2. **Búsqueda** → Workers buscan imágenes en Google
3. **Descarga** → Descarga imágenes candidatas
4. **Validación** → Valida calidad, tamaño, contenido
5. **Curación** → Guarda aprobadas en `banco_imagenes/`
6. **Rechazo** → Mueve rechazadas a `rejected/`
7. **Exportación** → Genera reportes Excel/CSV

## 📞 Soporte

Para problemas o preguntas:
1. Revisa los logs en `notifications_log.json`
2. Verifica el estado en `curation_status.json`
3. Consulta la API en `http://localhost:5000/status`

---

**Última actualización**: 2026-02-02
**Versión**: 2.0
**Total de productos**: 353
