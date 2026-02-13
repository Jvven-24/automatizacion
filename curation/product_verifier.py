"""
Sistema completo de validación de productos e imágenes
- Verifica que el producto tenga datos suficientes
- Detecta múltiples objetos en imágenes
- Verifica presencia de marca con OCR
- Rechaza imágenes incorrectas automáticamente
"""
try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import pytesseract
    HAS_OCR = True
    # Configuración de ruta de Tesseract para Windows
    import os
    tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    if os.path.exists(tesseract_path):
        pytesseract.pytesseract.tesseract_cmd = tesseract_path
    else:
        # Intentar otras rutas comunes si no está en la principal
        possible_paths = [
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe'
        ]
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                break
except ImportError:
    HAS_OCR = False
    print("⚠️  pytesseract no disponible - verificación de marca deshabilitada")

import re
from difflib import SequenceMatcher


class ProductValidator:
    """Validador completo de productos e imágenes"""
    
    # Marcas conocidas de electrodomésticos
    KNOWN_BRANDS = [
        'MABE', 'LG', 'SAMSUNG', 'WHIRLPOOL', 'FRIGIDAIRE', 'GE',
        'ELECTROLUX', 'BOSCH', 'PANASONIC', 'SONY', 'PHILIPS',
        'OSTER', 'BLACK+DECKER', 'CUISINART', 'KITCHENAID',
        'PREMIER', 'DISCOVERY', 'CETRON', 'AIWA', 'WESTINGHOUSE',
        'ACROS', 'JEF', 'DAIWA', 'UNIVERSAL', 'CORRIPIO', 'DAEWOO',
        'HAIER', 'HISENSE', 'TCL', 'INDURAMA', 'CHALLENGER',
        'SANKEY', 'NEDOCA', 'AQUA MASTER', 'COOL MASTER', 'GREE', 
        'KODAK', 'VIZIO', 'SHARP', 'TEKA', 'MIDEA', 'CANDY',
        'BEKO', 'ZANUSSI', 'ARISTON', 'AMANA', 'MAYTAG',
        'KENMORE', 'ROPER', 'ADMIRAL', 'SMART', 'TOSHIBA', 'GRS'
    ]
    
    def __init__(self, product_info):
        """
        Args:
            product_info: Dict con 'sku', 'description'
        """
        self.product_info = product_info
        self.sku = product_info.get('sku', '')
        self.description = product_info.get('description', '').upper()
        
    def has_sufficient_data(self):
        """
        Verifica que el producto tenga datos suficientes para buscar imágenes
        
        Returns:
            dict: {
                'is_valid': bool,
                'reason': str,
                'brand': str or None,
                'model': str or None,
                'confidence': int (0-100)
            }
        """
        result = {
            'is_valid': False,
            'reason': '',
            'brand': None,
            'model': None,
            'confidence': 0,
            'should_skip': False
        }
        
        # 1. Verificar que tenga descripción
        if not self.description or len(self.description) < 5:
            result['reason'] = "Descripción vacía o muy corta"
            result['should_skip'] = True
            return result
        
        # 2. Buscar marca
        brand = self._extract_brand()
        if not brand:
            # En lugar de saltar, permitir marcas genéricas para no perder productos
            brand = "GENERICO"
            result['reason'] = "Marca no identificada, usando 'GENERICO'"
            result['confidence'] += 10
        else:
            result['confidence'] += 40
        
        result['brand'] = brand
        
        # 3. Buscar modelo
        model = self._extract_model()
        if not model:
            result['reason'] = f"Marca '{brand}' identificada pero falta el modelo específico"
            result['should_skip'] = True
            return result
        
        result['model'] = model
        result['confidence'] += 40
        
        # 4. Verificar que no sea demasiado genérico
        generic_terms = ['VARIOS', 'SURTIDO', 'MIXTO', 'VARIADO', 'GENERICO']
        if any(term in self.description for term in generic_terms):
            result['reason'] = "Descripción demasiado genérica"
            result['should_skip'] = True
            return result
        
        result['confidence'] += 20
        
        # Todo OK
        result['is_valid'] = True
        result['reason'] = f"Producto válido: {brand} {model}"
        
        return result
    
    def get_search_query(self):
        """Genera la query de búsqueda según la REGLA 7"""
        brand = self._extract_brand() or ""
        model = self._extract_model() or ""
        
        # Extraer características (palabras que no son marca ni modelo ni comunes)
        common = {'DE', 'CON', 'PARA', 'SIN', 'POR', 'LBS', 'KG', 'PC', 'PCS', 'PIES', 'PULGADAS'}
        chars = []
        words = self.description.split()
        for w in words:
            if w != brand and w != model and w not in common and len(w) > 2:
                chars.append(w)
        
        features = " ".join(chars[:5]) # Limitar a las primeras 5 características
        
        query = f"{brand} {model} {features} product image official"
        return query.strip()
    
    def _extract_brand(self):
        """Extrae la marca de la descripción"""
        # Limpiar descripción de palabras de tipo comunes al inicio
        types_to_ignore = {
            'ABANICO', 'NEVERA', 'ESTUFA', 'AIRE', 'LAVADORA', 'MICROONDA', 'BOCINA', 'TELEVISOR', 
            'FREEZER', 'BEBEDERO', 'MESA', 'PEDESTAL', 'PARED', 'TECHO', 'COMEDOR', 'CENTRO', 
            'ESTAR', 'EXTRACTOR', 'ESQUINERO', 'DETECTOR', 'CARRITO', 'CUADRO', 'JUEGO', 
            'GAVETA', 'GAVETERO', 'GABINETE', 'PANEL', 'ESTANTE', 'MUEBLE', 'SOFA', 'SILLA',
            'SILLON', 'CAMA', 'COLCHON', 'BASE', 'BURO', 'COMODA', 'ESPEJO', 'ESCRITORIO',
            'LIBRERO', 'REPISA', 'ORGANIZADOR', 'ZAPATERA', 'JGO', 'CONTROL', 'REMOTO', 'PARA',
            'TABLET', 'CELULAR', 'SMARTPHONE', 'RELOJ', 'BATERIA', 'CARGADOR', 'CABLE',
            'SET', 'KIT', 'PIEZA', 'PIEZAS', 'UNIT', 'UNIDAD', 'CAJA', 'PACK', 'BOTELLA',
            'REPUESTO', 'ACCESORIO', 'SOPORTE', 'PORTAVEN', 'PROTECTOR', 'ESTUCHE', 'FUNDA',
            'MONITOR', 'TECLADO', 'MOUSE', 'AUDIO', 'RADIO', 'REPRODUCTOR',
            'ABANICOS', 'NEVERAS', 'ESTUFAS', 'AIRES', 'LAVADORAS', 'MICROONDAS', 'BOCINAS', 
            'TELEVISORES', 'FREEZERS', 'BEBEDEROS', 'MESAS', 'COMEDORES', 'EXTRACTORES', 
            'CUADROS', 'JUEGOS', 'GAVETAS', 'GAVETEROS', 'GABINETES', 'PANELES', 'ESTANTES', 
            'MUEBLES', 'SOFAS', 'SILLAS', 'SILLONES', 'CAMAS', 'COLCHONES', 'BASES', 'BUROS', 
            'COMODAS', 'ESPEJOS', 'ESCRITORIOS', 'LIBREROS', 'REPISAS', 'ORGANIZADORES', 
            'ZAPATERAS', 'CONTROLES', 'REMOTOS', 'TABLETS', 'CELULARES', 'SMARTPHONES', 
            'RELOJES', 'BATERIAS', 'CARGADORES', 'CABLES', 'SETS', 'KITS', 'PIEZAS', 
            'UNIDADES', 'CAJAS', 'PACKS', 'BOTELLAS', 'REPUESTOS', 'ACCESORIOS', 'SOPORTES', 
            'PROTECTORES', 'ESTUCHES', 'FUNDAS', 'MONITORES', 'TECLADOS', 'MOUSES'
        }
        types_to_ignore = {t.upper() for t in types_to_ignore}
        
        # Si la marca ya viene en el producto y no es "NAN" o vacía, usarla
        input_brand = self.product_info.get('brand', '')
        if input_brand and str(input_brand).upper() not in ['NAN', 'NONE', 'UNKNOWN', '']:
            return str(input_brand).upper()

        words = self.description.split()
        cleaned_description = self.description
        if words and words[0].upper() in types_to_ignore:
            cleaned_description = " ".join(words[1:])

        for brand in self.KNOWN_BRANDS:
            if brand in cleaned_description:
                return brand
        
        # Intentar extraer primera palabra en mayúsculas de la descripción limpia
        clean_words = cleaned_description.split()
        for word in clean_words:
            word_clean = word.strip('.,()"-')
            if len(word_clean) > 2 and word_clean.isupper() and not word_clean.isdigit():
                # Verificar que no sea una palabra común
                common_words = {
                    'DE', 'CON', 'PARA', 'SIN', 'POR', 'LBS', 'KG', 'PC', 'PCS', 'PIES', 'PULGADAS',
                    'CM', 'MM', 'MTS', 'WATT', 'VOLTS', 'AMP', 'BTU', 'PULG', 'FRIG'
                }
                if word_clean not in common_words and word_clean not in types_to_ignore:
                    return word_clean
        
        return None
    
    def _extract_model(self):
        """Extrae el modelo de la descripción"""
        # Buscar patrones de modelo (letras + números)
        # Ejemplos: JN10S, 14KG, FCDHCHA16F, etc.
        
        # Patrón 1: Letras seguidas de números (ej: JN10S, LG123)
        pattern1 = r'\b[A-Z]{2,}[0-9]+[A-Z0-9]*\b'
        matches1 = re.findall(pattern1, self.description)
        
        # Patrón 2: Números seguidos de letras (ej: 14KG, 10LBS)
        pattern2 = r'\b[0-9]+[A-Z]{2,}\b'
        matches2 = re.findall(pattern2, self.description)
        
        # Patrón 3: Combinaciones alfanuméricas largas
        pattern3 = r'\b[A-Z0-9]{5,}\b'
        matches3 = re.findall(pattern3, self.description)
        
        all_matches = matches1 + matches2 + matches3
        
        if all_matches:
            # Retornar el match más largo (probablemente el modelo)
            return max(all_matches, key=len)
        
        # Si no encuentra patrón, buscar números con unidades
        if any(unit in self.description for unit in ['KG', 'LBS', 'PC', 'PIES', 'PULGADAS']):
            # Extraer el número con su unidad
            pattern = r'\b[0-9]+\.?[0-9]*\s*(KG|LBS|PC|PIES|PULGADAS)\b'
            match = re.search(pattern, self.description)
            if match:
                return match.group(0)
        
        return None


class ImageValidator:
    """Validador de imágenes de productos"""
    
    def __init__(self, image_path, product_info):
        """
        Args:
            image_path: Ruta de la imagen
            product_info: Dict con información del producto
        """
        self.image_path = image_path
        self.product_info = product_info
        self.expected_brand = product_info.get('brand')
        
    def validate_image(self):
        """
        Valida que la imagen sea correcta para el producto
        
        Returns:
            dict: {
                'is_valid': bool,
                'reasons': list,
                'warnings': list,
                'brand_detected': bool,
                'multiple_objects': bool,
                'confidence': int (0-100)
            }
        """
        result = {
            'is_valid': True,
            'reasons': [],
            'warnings': [],
            'brand_detected': False,
            'multiple_objects': False,
            'text_found': '',
            'confidence': 100
        }
        
        # 1. Verificar múltiples objetos
        if not self._check_single_product(result):
            result['is_valid'] = False
        
        # 2. Verificar marca (solo si tenemos marca esperada)
        if result['is_valid'] and self.expected_brand:
            if not self._check_brand_presence(result):
                result['is_valid'] = False
        
        # 3. Verificar coincidencia de texto
        if result['is_valid']:
            self._check_text_match(result)
        
        # Ajustar confianza
        result['confidence'] = max(0, min(100, result['confidence']))
        
        return result
    
    def _check_single_product(self, result):
        """Verifica que la imagen contenga un solo producto"""
        if not HAS_CV2:
            result['warnings'].append("OpenCV no disponible - no se puede verificar múltiples objetos")
            return True
        
        try:
            img = cv2.imread(self.image_path)
            if img is None:
                return True
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Aplicar threshold adaptativo para mejorar detección
            thresh = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY_INV, 11, 2
            )
            
            # Detectar bordes
            edges = cv2.Canny(gray, 30, 100)
            
            # Encontrar contornos
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filtrar contornos significativos
            height, width = gray.shape
            min_area = (height * width) * 0.03  # Mínimo 3% del área
            max_area = (height * width) * 0.95  # Máximo 95% del área
            
            significant_contours = [
                c for c in contours 
                if min_area < cv2.contourArea(c) < max_area
            ]
            
            # Si hay más de 4 objetos grandes, probablemente múltiples productos
            if len(significant_contours) > 4:
                result['multiple_objects'] = True
                result['reasons'].append(
                    f"⚠️ MÚLTIPLES OBJETOS: Detectados {len(significant_contours)} objetos grandes. "
                    f"La imagen debe mostrar SOLO el producto específico."
                )
                result['confidence'] -= 50
                return False
            
            # Verificar si hay muchos objetos pequeños (típico de imágenes de catálogo)
            small_contours = [c for c in contours if cv2.contourArea(c) > min_area * 0.3]
            if len(small_contours) > 10:
                result['warnings'].append(
                    f"Detectados {len(small_contours)} objetos - posible imagen de catálogo con múltiples productos"
                )
                result['confidence'] -= 20
            
            return True
            
        except Exception as e:
            result['warnings'].append(f"Error en detección de objetos: {e}")
            return True
    
    def _check_brand_presence(self, result):
        """Verifica que la marca esté visible en la imagen"""
        if not HAS_OCR:
            result['warnings'].append("Tesseract OCR no disponible - no se puede verificar marca")
            return True
        
        try:
            # Abrir imagen
            img = Image.open(self.image_path)
            
            # Intentar OCR con múltiples pre-procesamientos para maximizar detección
            texts = []
            
            # 1. Imagen original (PIL)
            texts.append(pytesseract.image_to_string(img, lang='eng').upper())
            
            # 2. Si tenemos OpenCV, probar con binarización
            if HAS_CV2:
                try:
                    cv_img = cv2.imread(self.image_path)
                    if cv_img is not None:
                        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
                        # Intento 1: Threshold Gaussiano
                        thresh1 = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
                        texts.append(pytesseract.image_to_string(thresh1, lang='eng').upper())
                        
                        # Intento 2: Otsu (bueno para fondos limpios)
                        _, thresh2 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                        texts.append(pytesseract.image_to_string(thresh2, lang='eng').upper())
                        
                        # Intento 3: Pequeño escalado para letras pequeñas
                        resized = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
                        texts.append(pytesseract.image_to_string(resized, lang='eng').upper())
                except:
                    pass
            
            # Combinar todo el texto encontrado
            text_upper = " ".join(texts)
            result['text_found'] = text_upper[:500]
            
            # Buscar marca con limpieza de caracteres comunes
            def clean_text(t): return re.sub(r'[^A-Z0-9]', '', t)
            
            brand_clean = clean_text(self.expected_brand)
            text_clean = clean_text(text_upper)
            
            # 1. Coincidencia exacta o contenida (sin espacios)
            if brand_clean and brand_clean in text_clean:
                result['brand_detected'] = True
                result['confidence'] += 15
                return True
            
            # 2. Buscar marca con espacios o guiones
            if self.expected_brand in text_upper:
                result['brand_detected'] = True
                result['confidence'] += 15
                return True
            
            # 3. Buscar coincidencia parcial por palabras
            words = text_upper.split()
            for word in words:
                word_clean = clean_text(word)
                if not word_clean or len(word_clean) < 3: continue
                
                similarity = SequenceMatcher(None, self.expected_brand, word).ratio()
                if similarity >= 0.75:
                    result['brand_detected'] = True
                    result['warnings'].append(
                        f"Marca detectada con {similarity:.0%} similitud: '{word}' ≈ '{self.expected_brand}'"
                    )
                    result['confidence'] += 10
                    return True
            
            # Marca no encontrada
            if self.expected_brand == "GENERICO" or self.expected_brand not in ProductValidator.KNOWN_BRANDS:
                result['warnings'].append(f"Marca '{self.expected_brand}' no detectada, pero se permite por no ser marca crítica o ser genérica.")
                result['brand_detected'] = False
                result['confidence'] -= 10
                return True

            result['reasons'].append(
                f"⚠️ MARCA NO DETECTADA: La marca '{self.expected_brand}' es OBLIGATORIA (Marca Conocida) y no es visible en la imagen. "
                f"REGLA CRÍTICA 3 y 6: Marca no visible o incorrecta -> RECHAZAR."
            )
            result['is_valid'] = False # RECHAZO AUTOMÁTICO solo para marcas conocidas
            result['confidence'] = 0
            return False
            
        except Exception as e:
            result['warnings'].append(f"Error en OCR: {e}")
            return True
    
    def _check_text_match(self, result):
        """Verifica coincidencia de texto con la descripción"""
        if not HAS_OCR:
            return
        
        try:
            img = Image.open(self.image_path)
            text = pytesseract.image_to_string(img, lang='eng')
            text_upper = text.upper()
            
            # Extraer palabras clave de la descripción
            description = self.product_info.get('description', '').upper()
            keywords = [
                word for word in description.split() 
                if len(word) > 3 and not word.isdigit()
            ]
            
            # Contar coincidencias
            matches = sum(1 for keyword in keywords if keyword in text_upper)
            match_ratio = matches / len(keywords) if keywords else 0
            
            if match_ratio < 0.2:
                result['warnings'].append(
                    f"Pocas coincidencias de texto ({match_ratio:.0%}) - verificar que sea el producto correcto"
                )
                result['confidence'] -= 15
            elif match_ratio > 0.5:
                result['confidence'] += 10
                
            # NUEVO: REGLA 2: Validación estricta de tipo de producto
            self._check_type_correspondence(text_upper, result)
                
        except Exception as e:
            result['warnings'].append(f"Error verificando texto: {e}")

    def _check_type_correspondence(self, text_found, result):
        """Verifica que el tipo de producto coincida (Evitar que un freezer sea un televisor)"""
        product_types = {
            'NEVERA': ['NEVERA', 'REFRIGERADOR', 'FRIDGE', 'FREEZER', 'CONGELADOR'],
            'ESTUFA': ['ESTUFA', 'COCINA', 'STOVE', 'ORNO', 'OVEN', 'QUEMADOR'],
            'TELEVISOR': ['TV', 'TELEVISOR', 'TELEVISION', 'SMART', 'PANTALLA', 'LED', 'QLED'],
            'LAVADORA': ['LAVADORA', 'WASHING', 'WASHER', 'SECADORA', 'DRYER', 'LAVADO'],
            'MICROONDA': ['MICROONDA', 'MICROWAVE', 'HORNO'],
            'ABANICO': ['ABANICO', 'FAN', 'VENTILADOR', 'PARED', 'PEDESTAL', 'TECHO'],
            'AIRE': ['AIRE', 'AC', 'SPLIT', 'ACONDICIONADO', 'INVERTER', 'WINDOW'],
            'BOCINA': ['BOCINA', 'SPEAKER', 'AUDIO', 'PARLANTE', 'BLUETOOTH', 'SOUND']
        }
        
        description = self.product_info.get('description', '').upper()
        
        # Identificar el tipo de producto solicitado
        target_type = None
        for p_type, keywords in product_types.items():
            if p_type in description or any(k in description for k in keywords):
                target_type = p_type
                break
        
        if not target_type:
            return # No pudimos identificar el tipo, no podemos validar correspondencia negativa
            
        # Verificar si el texto encontrado tiene palabras de OTRO tipo que sean excluyentes
        for p_type, keywords in product_types.items():
            if p_type == target_type:
                continue
            
            # Si el texto encontrado tiene palabras clave de OTRO tipo muy específicas
            # Ej: Si es un TV y el texto dice "REFRIGERADOR"
            if any(k in text_found for k in keywords if len(k) > 4):
                # Pero primero ver que no sea una coincidencia débil
                result['reasons'].append(
                    f"⚠️ POSIBLE ERROR DE CORRESPONDENCIA: Se busca {target_type} "
                    f"pero se detectaron términos relacionados con {p_type}. "
                    f"REGLA CRÍTICA 2: NO GENERAR IMAGEN si no hay seguridad 100%."
                )
                result['is_valid'] = False
                result['confidence'] = 0
                return


def validate_product_for_search(product_info):
    """
    Valida si un producto tiene suficientes datos para buscar imágenes
    
    Args:
        product_info: Dict con información del producto
        
    Returns:
        dict con resultado de validación
    """
    validator = ProductValidator(product_info)
    return validator.has_sufficient_data()


def validate_product_image(image_path, product_info):
    """
    Valida que una imagen sea correcta para un producto
    
    Args:
        image_path: Ruta de la imagen
        product_info: Dict con información del producto (debe incluir 'brand')
        
    Returns:
        dict con resultado de validación
    """
    validator = ImageValidator(image_path, product_info)
    return validator.validate_image()


# Ejemplo de uso
if __name__ == "__main__":
    # Ejemplo 1: Producto con datos suficientes
    product1 = {
        'sku': '5352',
        'description': 'Nevera Jef 10 JEF JN10S'
    }
    
    result1 = validate_product_for_search(product1)
    print("=== Validación de Producto 1 ===")
    print(f"Válido: {result1['is_valid']}")
    print(f"Marca: {result1['brand']}")
    print(f"Modelo: {result1['model']}")
    print(f"Razón: {result1['reason']}")
    print(f"¿Saltar?: {result1['should_skip']}")
    
    # Ejemplo 2: Producto sin datos suficientes
    product2 = {
        'sku': '1234',
        'description': 'Electrodoméstico varios'
    }
    
    result2 = validate_product_for_search(product2)
    print("\n=== Validación de Producto 2 ===")
    print(f"Válido: {result2['is_valid']}")
    print(f"Razón: {result2['reason']}")
    print(f"¿Saltar?: {result2['should_skip']}")
    
    # Ejemplo 3: Validar imagen
    if result1['is_valid']:
        product1['brand'] = result1['brand']
        image_result = validate_product_image('test_image.jpg', product1)
        print("\n=== Validación de Imagen ===")
        print(f"Válida: {image_result['is_valid']}")
        print(f"Confianza: {image_result['confidence']}%")
        print(f"Marca detectada: {image_result['brand_detected']}")
        print(f"Múltiples objetos: {image_result['multiple_objects']}")
        
        if image_result['reasons']:
            print("\nRazones de rechazo:")
            for reason in image_result['reasons']:
                print(f"  • {reason}")
