# 🎯 SISTEMA DE RECOLECCIÓN DE IMÁGENES - COMPLETADO

## ✅ Estado Actual: **100% PROCESADO**

### 🚀 Servicios Activos:

1. **🎨 Gestor de Productos Web** - http://localhost:5000
   - Interfaz moderna para revisar productos
   - Aprobar o rechazar productos manualmente
   - Búsqueda y filtros en tiempo real
   - Estadísticas actualizadas
   - **¡NUEVA FUNCIONALIDAD!**

2. **✅ API REST** - Disponible en http://localhost:5000/api
   - Acceso a datos en tiempo real
   - Estadísticas actualizadas
   - Búsqueda de productos
   - **Nuevo endpoint**: PUT /api/products/{sku}/status

3. **📊 Dashboard** - http://localhost:5000/dashboard
   - Visualización de estadísticas
   - Análisis de calidad

3. **✅ Dashboard Web** - Abierto en tu navegador
   - Visualización en tiempo real
   - Se actualiza automáticamente cada 10 segundos
   - Filtros por estado y búsqueda

---

## 📊 Cómo Funciona el Sistema:

### 1️⃣ **Recolección de Imágenes**
El sistema busca imágenes automáticamente para cada producto en tu lista usando:
- Nombre del producto
- Marca
- SKU
- Descripción

### 2️⃣ **Evaluación de Calidad (7 Verificadores)**
Cada imagen se evalúa con:
- ✅ **Resolución** (20%) - Mínimo 800x800 píxeles
- ✅ **Nitidez** (25%) - Detecta imágenes borrosas
- ✅ **Fondo Blanco** (20%) - Verifica fondo limpio
- ✅ **Brillo** (10%) - Iluminación óptima
- ✅ **Contraste** (10%) - Definición del producto
- ✅ **Aspect Ratio** (10%) - Proporciones correctas
- ✅ **Tamaño de Archivo** (5%) - Optimización

### 3️⃣ **Clasificación Automática**
- 🎯 **EXCELLENT** (≥85 puntos) - ¡Imagen perfecta!
- ✅ **OK** (70-84 puntos) - Calidad aceptable
- ⚠️ **WARNING** (50-69 puntos) - Busca mejor imagen
- ❌ **REJECTED** (<50 puntos) - Rechaza y busca otra
- ⏳ **PENDING** - Esperando procesamiento

### 4️⃣ **Reintentos Inteligentes**
- Si una imagen es WARNING o REJECTED, busca automáticamente una mejor
- Máximo 3 intentos por producto
- Guarda las rechazadas en `rejected/` con timestamp

---

## 🖥️ Interfaces Disponibles:

### 📱 **Dashboard Web** (Recomendado)
- **Ubicación**: `web-catalog/dashboard.html` (Ya abierto en tu navegador)
- **Actualización**: Automática cada 10 segundos
- **Funciones**:
  - Ver todos los productos
  - Filtrar por estado
  - Buscar por SKU/nombre
  - Ver imágenes y métricas de calidad

### 🌐 **API REST** 
- **URL Base**: http://localhost:5000
- **Documentación**: http://localhost:5000/api/docs

**Endpoints principales:**
```
GET  /api/statistics          - Estadísticas generales
GET  /api/products             - Lista de productos
GET  /api/products/{sku}       - Producto específico
GET  /api/products/status/EXCELLENT - Productos excelentes
GET  /api/search?q=texto       - Buscar productos
GET  /api/image/{sku}          - Obtener imagen
```

### 💻 **Comandos de Terminal**

Abre una **nueva terminal** (PowerShell) y ejecuta:

```powershell
# Ver estadísticas en tiempo real
python main.py stats

# Exportar datos
python main.py export

# Exportar solo JSON
python main.py export --format json

# Exportar solo CSV
python main.py export --format csv

# Exportar a Excel
python main.py export --format excel
```

---

## 📁 Estructura de Archivos:

```
automatizacion/
├── 📦 banco_imagenes/          ← Imágenes APROBADAS (EXCELLENT y OK)
├── 🗑️ rejected/                ← Imágenes RECHAZADAS (con timestamp)
├── 📤 exports/                 ← Datos exportados (JSON, CSV, Excel)
├── 📊 curation_status.json    ← Estado actual de todos los productos
├── 🔔 notifications_log.json  ← Historial de notificaciones
└── 📋 products_parsed.json    ← Lista de productos a procesar
```

---

## 🔔 Notificaciones del Sistema:

El sistema te notificará cuando:
- ✨ Encuentra una imagen mejor que la actual
- 🎯 Encuentra un match excelente (>85%)
- ❌ Rechaza una imagen por baja calidad
- 🔄 Intenta buscar una mejor imagen
- ✅ Completa un ciclo de procesamiento

---

## 📈 Monitoreo en Tiempo Real:

### Opción 1: Dashboard Web
1. El dashboard ya está abierto en tu navegador
2. Se actualiza automáticamente
3. Muestra estadísticas en tiempo real

### Opción 2: Ver en Consola
Abre una nueva terminal y ejecuta:
```powershell
cd c:\Users\jeven\Downloads\automatizacion\automatizacion
python main.py stats
```

### Opción 3: API
Abre tu navegador en:
- http://localhost:5000/api/statistics
- http://localhost:5000/api/products

---

## 🛑 Detener el Sistema:

1. Ve a la terminal donde está corriendo el sistema
2. Presiona `Ctrl + C`
3. El sistema guardará el estado antes de cerrar

---

## 🔄 Reiniciar el Sistema:

```powershell
cd c:\Users\jeven\Downloads\automatizacion\automatizacion
python main.py both
```

O simplemente ejecuta:
```powershell
.\start.bat
```

---

## 💡 Consejos Importantes:

1. **Deja el sistema corriendo** - Procesará todas las imágenes automáticamente
2. **Revisa el dashboard** - Es la forma más visual de ver el progreso
3. **Exporta regularmente** - Para tener respaldos de los datos
4. **Revisa `rejected/`** - Para ver qué imágenes fueron rechazadas y por qué
5. **Las notificaciones te alertarán** - Sobre hallazgos importantes

---

## 📊 Ejemplo de Progreso:

```
Total Productos: 150
├── ✅ EXCELLENT: 45 (30%)
├── ✅ OK: 60 (40%)
├── ⚠️ WARNING: 20 (13%)
├── ❌ REJECTED: 10 (7%)
└── ⏳ PENDING: 15 (10%)

Calidad Promedio: 76.5/100
```

---

## 🎯 Próximos Pasos:

1. ✅ **Sistema iniciado** - Ya está procesando
2. 📊 **Monitorea el dashboard** - Ver progreso en tiempo real
3. 📤 **Exporta cuando termine** - Guarda los resultados
4. 🔍 **Revisa las métricas** - Analiza la calidad de las imágenes

---

## 📞 Comandos Rápidos:

```powershell
# Ver estadísticas
python main.py stats

# Exportar todo
python main.py export

# Ver ayuda
python main.py --help

# Verificar dependencias
python main.py check
```

---

**🎉 ¡El sistema está funcionando correctamente!**

Revisa el dashboard web o ejecuta `python main.py stats` en otra terminal para ver el progreso en tiempo real.

---

**Última actualización**: 2026-02-03 13:51:00
**Estado**: ✅ ACTIVO
**Servicios**: Curador + API + Dashboard
