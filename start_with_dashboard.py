"""
Script para abrir el dashboard y reiniciar el sistema completo
"""
import webbrowser
import os
import subprocess
import time
import sys

def main():
    print("="*70)
    print("  INICIANDO SISTEMA COMPLETO CON 350 PRODUCTOS")
    print("="*70)
    
    # Ruta del dashboard
    dashboard_path = os.path.join(os.path.dirname(__file__), "web-catalog", "dashboard.html")
    dashboard_url = f"file:///{os.path.abspath(dashboard_path).replace(os.sep, '/')}"
    
    # También abrir la API
    api_url = "http://localhost:5000/status"
    
    print(f"\n📊 Abriendo dashboard de monitoreo...")
    print(f"   Dashboard: {dashboard_url}")
    print(f"   API Status: {api_url}")
    
    # Abrir en el navegador predeterminado
    try:
        webbrowser.open(dashboard_url)
        print("   ✅ Dashboard abierto")
        time.sleep(2)
        webbrowser.open(api_url)
        print("   ✅ API Status abierto")
    except Exception as e:
        print(f"   ⚠️  Error abriendo navegador: {e}")
        print(f"\n   Abre manualmente:")
        print(f"   • Dashboard: {dashboard_url}")
        print(f"   • API: {api_url}")
    
    print(f"\n🚀 Iniciando sistema de automatización...")
    print(f"   Total de productos: 350")
    print(f"   Servidor API: http://localhost:5000")
    print(f"   Curador: Procesando en segundo plano")
    print(f"\n   Presiona Ctrl+C para detener\n")
    print("="*70)
    
    # Iniciar el sistema
    try:
        subprocess.run([sys.executable, "main.py", "both"])
    except KeyboardInterrupt:
        print("\n\n⏹️  Sistema detenido por el usuario")
        print("\nPara ver resultados:")
        print("  • python main.py stats")
        print("  • python main.py export --format all")

if __name__ == "__main__":
    main()
