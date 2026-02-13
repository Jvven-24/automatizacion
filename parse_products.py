import re
import json

def parse_line(line):
    # Skip header
    if line.startswith("SKU"):
        return None
    
    parts = line.strip().split()
    if len(parts) < 5:
        return None
    
    # Heuristic parsing:
    # We know the last part is Tag (sometimes multi-word? looks like single word camelCase or distinct)
    # The list format seems to be fixed-width or tab separated? 
    # Looking at the file content: "4237 ABANICO AMERICAN DE PARED AW-18 AMERICAN AW-18 Abanicos"
    # It seems to be space separated.
    # Let's try to extract based on semantic parts if possible.
    # Actually, the previous extraction output just spaces them out.
    # Let's use the full "Nombre" as the product description, and "Marca" + "Modelo" for precision.
    
    # We can try to split by the known columns if we assume the structure.
    # But it's messy.
    # Let's just take the "Nombre" part.
    # In "4237 ABANICO AMERICAN DE PARED AW-18 AMERICAN AW-18 Abanicos"
    # SKU: 4237
    # Tags: Abanicos (last word)
    # Model: AW-18 (second to last block usually?)
    # Brand: AMERICAN (third to last?)
    
    # Let's just use the full line excluding SKU and Tags for the search query.
    # It might be safer.
    
    # Remove SKU (first token)
    # Remove Tag (last token)
    # The middle is the description.
    
    tokens = line.strip().split()
    if not tokens:
        return None
        
    sku = tokens[0]
    tag = tokens[-1]
    
    # join the middle
    description = " ".join(tokens[1:-1])
    
    return {
        "sku": sku,
        "description": description,
        "tag": tag,
        "search_query": f"{description} fondo blanco"
    }

products = []
with open("products_list.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()
    for line in lines[1:]: # skip header and line numbers if present
        # The file has line numbers "1: ..." added by view_file tool? 
        # No, the view_file output shows text with line numbers on the left, but the file I wrote "products_list.txt" 
        # with the python script earlier did NOT have line numbers. 
        # The view_file output SAYS: "The following code has been modified to include a line number..."
        # So the actual file does NOT have line numbers.
        
        # However, the previous `run_command` output showed: "SKU Nombre Marca Modelo Etiquetas"
        # So line 0 is header.
        p = parse_line(line)
        if p:
            products.append(p)

with open("products_parsed.json", "w", encoding="utf-8") as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print(f"Parsed {len(products)} products.")
