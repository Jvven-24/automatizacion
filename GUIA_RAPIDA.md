# 🚀 Guía Rápida de Uso

## ✅ El Sistema Está Corriendo

El sistema de curación de imágenes está actualmente procesando imágenes con el nuevo sistema de verificación multi-nivel.

## 📊 Cómo Ver los Datos

### Opción 1: Dashboard Web (Recomendado)
1. Abre el archivo: `web-catalog/dashboard.html` en tu navegador
2. El dashboard se actualizará automáticamente cada 10 segundos
3. Puedes filtrar por estado (EXCELLENT, OK, WARNING, REJECTED, PENDING)
4. Buscar productos por SKU o descripción

### Opción 2: Ver Estadísticas en Consola
Abre una nueva terminal y ejecuta:
```bash
python main.py stats
```

### Opción 3: Exportar Datos
Abre una nueva terminal y ejecuta:
```bash
# Exportar todo
python main.py export

# O exportar formato específico
python main.py export --format json
python main.py export --format csv
python main.py export --format excel
```

Los archivos exportados se guardarán en la carpeta `exports/`

### Opción 4: API REST
Si la API está corriendo en http://localhost:5000, puedes acceder a:

**Endpoints disponibles:**
- `GET /api/statistics` - Estadísticas generales
- `GET /api/products` - Lista de productos
- `GET /api/products/{sku}` - Producto específico
- `GET /api/products/status/EXCELLENT` - Productos excelentes
- `GET /api/products/status/OK` - Productos OK
- `GET /api/products/status/WARNING` - Productos con advertencia
- `GET /api/search?q=texto` - Buscar productos
- `GET /api/image/{sku}` - Obtener imagen

**Ejemplos con PowerShell:**
```powershell
# Ver estadísticas
Invoke-WebRequest -Uri "http://localhost:5000/api/statistics" | Select-Object -ExpandProperty Content

# Ver productos excelentes
Invoke-WebRequest -Uri "http://localhost:5000/api/products/status/EXCELLENT" | Select-Object -ExpandProperty Content

# Buscar un producto
Invoke-WebRequest -Uri "http://localhost:5000/api/search?q=abanico" | Select-Object -ExpandProperty Content
```

## 📈 Sistema de Verificación Multi-Nivel

Cada imagen se evalúa con **7 verificadores**:

1. **Resolución** (20%) - Tamaño y calidad de píxeles
2. **Nitidez** (25%) - Detección de blur
3. **Fondo Blanco** (20%) - Análisis de fondo
4. **Brillo** (10%) - Iluminación óptima
5. **Contraste** (10%) - Definición del producto
6. **Aspect Ratio** (10%) - Proporciones
7. **Tamaño de Archivo** (5%) - Optimización

**Clasificación:**
- 🎯 **EXCELLENT** (≥85 puntos) - Producto óptimo, 100% match
- ✅ **OK** (70-84 puntos) - Calidad aceptable
- ⚠️ **WARNING** (50-69 puntos) - Busca mejor imagen automáticamente
- ❌ **REJECTED** (<50 puntos) - Rechaza y busca otra automáticamente

## 🔔 Notificaciones

El sistema envía notificaciones cuando:
- ✨ Encuentra una imagen mejor que la actual
- 🎯 Encuentra un match excelente (>85%)
- ❌ Rechaza una imagen por baja calidad
- 🔄 Intenta buscar una mejor imagen

## 📁 Archivos Importantes

- `curation_status.json` - Estado actual de todas las imágenes
- `banco_imagenes/` - Imágenes aprobadas
- `rejected/` - Imágenes rechazadas (con timestamp)
- `exports/` - Datos exportados
- `notifications_log.json` - Historial de notificaciones

## 🛑 Detener el Sistema

Presiona `Ctrl+C` en la terminal donde está corriendo el sistema.

## 🔄 Reiniciar el Sistema

```bash
# Ejecutar solo el curador
python main.py curator

# Ejecutar curador + API
python main.py both

# O usar el script de inicio
start.bat
```

## 💡 Consejos

1. **Deja el sistema corriendo** - Procesará todas las imágenes automáticamente
2. **Revisa las notificaciones** - Te alertará sobre hallazgos importantes
3. **Exporta los datos regularmente** - Para tener respaldos
4. **Usa el dashboard** - Es la forma más visual de ver el progreso
5. **Revisa la carpeta rejected/** - Para ver qué imágenes fueron rechazadas y por qué

## 📞 Comandos Útiles

```bash
# Ver estadísticas
python main.py stats

# Exportar datos
python main.py export

# Verificar dependencias
python main.py check

# Ver ayuda
python main.py --help
```

---

**¡El sistema está funcionando! 🎉**

Revisa el dashboard web o ejecuta `python main.py stats` en otra terminal para ver el progreso.
