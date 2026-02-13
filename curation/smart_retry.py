from .product_verifier import ProductValidator

def get_better_query(product, attempt_count=0):
    """
    Genera una query 'más inteligente' siguiendo la REGLA 7 y 1 del sistema.
    Query base: [MARCA] [MODELO] [CARACTERÍSTICAS] product image official
    """
    validator = ProductValidator(product)
    brand = validator._extract_brand() or ""
    model = validator._extract_model() or ""
    description = product.get('description', '').upper()
    
    # Extraer características relevantes
    common = {'DE', 'CON', 'PARA', 'SIN', 'POR', 'LBS', 'KG', 'PC', 'PCS', 'PIES', 'PULGADAS'}
    chars = [w for w in description.split() if w != brand and w != model and w not in common and len(w) > 2]
    features = " ".join(chars[:4])
    
    base_query = f"{brand} {model} {features}".strip()
    
    if attempt_count == 0:
        return f"{base_query} product image official"
    elif attempt_count == 1:
        return f"{base_query} high resolution white background"
    elif attempt_count == 2:
        return f"{base_query} site:manufacturer-website OR site:retailer"
    elif attempt_count == 3:
        # Último intento con el modelo específico únicamente para evitar ruido
        return f"{brand} {model} official product photo"
            
    return f"{description} product image official"
