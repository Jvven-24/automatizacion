import json
import os
import sys
# Add current dir to path
sys.path.insert(0, os.getcwd())
from curation.product_verifier import ProductValidator

def fix():
    status_file = 'curation_status.json'
    if not os.path.exists(status_file):
        print("No status file found")
        return
        
    with open(status_file, 'r', encoding='utf-8') as f:
        status = json.load(f)
        
    count = 0
    for sku, data in status.items():
        if data.get('status') == 'REJECTED':
            reason = data.get('reason', '')
            if 'MARCA NO DETECTADA' in reason:
                # Extract brand between single quotes
                try:
                    import re
                    match = re.search(r"marca '([^']+)'", reason)
                    if match:
                        brand = match.group(1)
                        if brand not in ProductValidator.KNOWN_BRANDS:
                            # This should not have been a hard reject
                            # Set to PENDING so curator re-processes it with new logic
                            data['status'] = 'PENDING'
                            data['reason'] = f"Re-evaluación programada: Marca '{brand}' no es obligatoria."
                            count += 1
                except:
                    pass
    
    if count > 0:
        with open(status_file, 'w', encoding='utf-8') as f:
            json.dump(status, f, indent=2, ensure_ascii=False)
        print(f"Updated {count} products to PENDING for re-evaluation.")
    else:
        print("No products needed updating.")

if __name__ == "__main__":
    fix()
