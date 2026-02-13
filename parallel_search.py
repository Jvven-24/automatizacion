import json
import os
import subprocess
import sys
import math

def split_products(products_file, num_chunks):
    """Divide la lista de productos en trozos equitativos"""
    with open(products_file, 'r', encoding='utf-8') as f:
        products = json.load(f)
    
    total = len(products)
    chunk_size = math.ceil(total / num_chunks)
    
    chunks = []
    for i in range(0, total, chunk_size):
        chunks.append(products[i:i + chunk_size])
    
    return chunks

def main():
    # Parámetros
    num_consoles = 6  # Número de consolas paralelas
    products_file = "products_parsed.json"
    worker_script = "search_worker.py"
    
    if not os.path.exists(products_file):
        print(f"❌ No se encontró {products_file}")
        return

    print(f"🚀 Iniciando Multi-Tasking: {num_consoles} consolas paralelas...")
    
    # Dividir productos
    chunks = split_products(products_file, num_consoles)
    
    # Crear carpeta temporal para trozos si no existe
    temp_dir = "temp_chunks"
    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    processes = []
    for i, chunk in enumerate(chunks):
        chunk_file = os.path.join(temp_dir, f"chunk_{i}.json")
        with open(chunk_file, 'w', encoding='utf-8') as f:
            json.dump(chunk, f, indent=2, ensure_ascii=False)
        
        print(f"📂 Consola {i+1}: Procesando {len(chunk)} productos...")
        
        # Ejecutar worker de forma silenciosa
        command = [sys.executable, worker_script, "--chunk", chunk_file, "--id", str(i+1)]
        subprocess.Popen(command)
    
    print("\n✅ Todas las consolas han sido lanzadas.")
    print("🖥️  Puedes ver el progreso en las ventanas independientes.")

if __name__ == "__main__":
    main()
