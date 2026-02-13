import os
import json
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATUS_FILE = os.path.join(BASE_DIR, "curation_status.json")
IMAGES_DIR = os.path.join(BASE_DIR, "banco_imagenes")
REJECTED_DIR = os.path.join(BASE_DIR, "rejected")

def cleanup():
    print("🧹 Iniciando limpieza de imágenes...")
    
    if not os.path.exists(STATUS_FILE):
        print("❌ No se encontró curation_status.json")
        return

    with open(STATUS_FILE, 'r', encoding='utf-8') as f:
        status_map = json.load(f)

    files = os.listdir(IMAGES_DIR)
    removed_count = 0
    kept_count = 0

    for file in files:
        if not file.lower().endswith(('.jpg', '.png', '.jpeg')):
            continue
            
        sku = file.split('_')[0]
        file_path = os.path.join(IMAGES_DIR, file)
        
        should_remove = False
        reason = ""

        if sku in status_map:
            status = status_map[sku].get('status', 'PENDING')
            if status == 'REJECTED':
                should_remove = True
                reason = "Estado REJECTED"
            elif status == 'SKIP':
                should_remove = True
                reason = "Estado SKIP"
        else:
            # Huérfano (no está en el mapa de curación)
            # Pero solo si el mapa ya procesó muchos archivos, para no borrar descargas nuevas
            if len(status_map) > 100: 
                should_remove = True
                reason = "Huérfano (no en status_map)"

        if should_remove:
            # Mover a rejected o borrar
            try:
                # Si es REJECTED intentamos moverlo por si acaso, si es huérfano borramos
                if status_map.get(sku, {}).get('status') == 'REJECTED':
                    dest = os.path.join(REJECTED_DIR, file)
                    if not os.path.exists(dest):
                        shutil.move(file_path, dest)
                    else:
                        os.remove(file_path)
                else:
                    os.remove(file_path)
                removed_count += 1
            except Exception as e:
                print(f"Error borrando {file}: {e}")
        else:
            kept_count += 1

    print(f"✅ Limpieza completada.")
    print(f"   🗑️  Imágenes eliminadas/movidas: {removed_count}")
    print(f"   📦 Imágenes conservadas (OK/EXCELLENT/WARNING/PENDING): {kept_count}")

if __name__ == "__main__":
    cleanup()
