@echo off
REM Script de inicio rápido para Windows

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║   🎯 SISTEMA DE CURACIÓN DE IMÁGENES DE PRODUCTOS           ║
echo ║      Con Verificación Multi-Nivel y Notificaciones          ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.
echo.
echo Selecciona una opción:
echo.
echo 1. Ejecutar SOLO el Curador (procesamiento de imágenes)
echo 2. Ejecutar SOLO la API (servidor REST)
echo 3. Ejecutar AMBOS (Curador + API)
echo 4. Ver Estadísticas
echo 5. Exportar Datos
echo 6. Verificar Dependencias
echo 7. Salir
echo.
set /p opcion="Ingresa el número de opción: "

if "%opcion%"=="1" (
    echo.
    echo 🚀 Iniciando Curador...
    python main.py curator
) else if "%opcion%"=="2" (
    echo.
    echo 🚀 Iniciando API...
    python main.py api
) else if "%opcion%"=="3" (
    echo.
    echo 🚀 Iniciando Sistema Completo...
    python main.py both
) else if "%opcion%"=="4" (
    echo.
    python main.py stats
    pause
) else if "%opcion%"=="5" (
    echo.
    echo Selecciona formato de exportación:
    echo 1. JSON
    echo 2. CSV
    echo 3. Excel
    echo 4. Estadísticas
    echo 5. Todos
    set /p formato="Formato: "
    
    if "%formato%"=="1" python main.py export --format json
    if "%formato%"=="2" python main.py export --format csv
    if "%formato%"=="3" python main.py export --format excel
    if "%formato%"=="4" python main.py export --format statistics
    if "%formato%"=="5" python main.py export --format all
    pause
) else if "%opcion%"=="6" (
    echo.
    python main.py check
    pause
) else if "%opcion%"=="7" (
    echo.
    echo 👋 Hasta luego!
    exit
) else (
    echo.
    echo ❌ Opción inválida
    pause
)
