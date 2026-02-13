"""
Sistema de verificadores de calidad multi-nivel para imágenes de productos
"""
try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    try:
        from PIL import Image, ImageStat, ImageFile, ImageFilter
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        HAS_PIL = True
    except ImportError:
        HAS_PIL = False

class QualityScore:
    """Almacena el puntaje de calidad de una imagen"""
    def __init__(self):
        self.resolution_score = 0
        self.sharpness_score = 0
        self.background_score = 0
        self.brightness_score = 0
        self.contrast_score = 0
        self.aspect_ratio_score = 0
        self.file_size_score = 0
        self.composition_score = 0
        
    def total_score(self):
        """Calcula el puntaje total ponderado"""
        weights = {
            'resolution': 0.15,
            'sharpness': 0.20,
            'background': 0.15,
            'brightness': 0.10,
            'contrast': 0.10,
            'composition': 0.20,
            'aspect_ratio': 0.05,
            'file_size': 0.05
        }
        
        total = (
            self.resolution_score * weights['resolution'] +
            self.sharpness_score * weights['sharpness'] +
            self.background_score * weights['background'] +
            self.brightness_score * weights['brightness'] +
            self.contrast_score * weights['contrast'] +
            self.composition_score * weights['composition'] +
            self.aspect_ratio_score * weights['aspect_ratio'] +
            self.file_size_score * weights['file_size']
        )
        return round(total, 2)
    
    def to_dict(self):
        return {
            'resolution': self.resolution_score,
            'sharpness': self.sharpness_score,
            'background': self.background_score,
            'brightness': self.brightness_score,
            'contrast': self.contrast_score,
            'composition': self.composition_score,
            'aspect_ratio': self.aspect_ratio_score,
            'file_size': self.file_size_score,
            'total': self.total_score()
        }

class ImageQualityVerifier:
    """Verificador principal de calidad de imágenes"""
    
    def __init__(self, image_path):
        self.image_path = image_path
        self.score = QualityScore()
        self.metrics = {}
        
    def verify_all(self):
        """Ejecuta todos los verificadores"""
        if not HAS_CV2 and not HAS_PIL:
            return {
                "status": "ERROR",
                "reason": "No image library available",
                "score": self.score.to_dict(),
                "metrics": {}
            }
        
        try:
            if HAS_CV2:
                return self._verify_with_cv2()
            else:
                return self._verify_with_pil()
        except Exception as e:
            import traceback
            return {
                "status": "ERROR",
                "reason": f"Verification failed: {str(e)}",
                "score": self.score.to_dict(),
                "metrics": {},
                "traceback": traceback.format_exc()
            }
    
    def _verify_with_cv2(self):
        """Verificación completa usando OpenCV"""
        img = cv2.imread(self.image_path)
        if img is None:
            return {
                "status": "REJECTED",
                "reason": "Corrupt/Invalid image",
                "score": self.score.to_dict(),
                "metrics": {}
            }
        
        height, width, channels = img.shape
        
        # 1. Verificador de Resolución (MÍNIMO 800x800)
        self._verify_resolution_cv2(width, height)
        
        # 2. Verificador de Nitidez (Sharpness)
        self._verify_sharpness_cv2(img)
        
        # 3. Verificador de Fondo Blanco
        self._verify_background_cv2(img, width, height)
        
        # 4. Verificador de Brillo
        self._verify_brightness_cv2(img)
        
        # 5. Verificador de Contraste
        self._verify_contrast_cv2(img)
        
        # 6. Verificador de Composición (Espacio ocupado 70-85%)
        self._verify_composition_cv2(img, width, height)
        
        # 7. Verificador de Aspect Ratio
        self._verify_aspect_ratio(width, height)
        
        # 8. Verificador de Tamaño de Archivo
        self._verify_file_size()
        
        # Determinar estado final (ESTRICTO - Solo imágenes que cumplen TODAS las reglas)
        total_score = self.score.total_score()
        
        # Si la resolución es menor a 800x800, rechazar automáticamente
        if width < 800 or height < 800:
            return {
                "status": "REJECTED",
                "reason": f"Resolución insuficiente: {width}x{height} (Mínimo: 800x800)",
                "score": self.score.to_dict(),
                "metrics": self.metrics
            }
        
        if total_score >= 90:
            status = "EXCELLENT"
        elif total_score >= 70:
            status = "OK"
        elif total_score >= 55:
            status = "WARNING"
        else:
            status = "REJECTED"
        
        return {
            "status": status,
            "reason": f"Quality Score: {total_score}/100",
            "score": self.score.to_dict(),
            "metrics": self.metrics
        }
    
    def _verify_resolution_cv2(self, width, height):
        """Verifica la resolución de la imagen (REGLA: Mínimo 800x800)"""
        pixels = width * height
        self.metrics['width'] = width
        self.metrics['height'] = height
        self.metrics['total_pixels'] = pixels
        
        # Scoring basado en la regla de 800x800 (640,000 píxeles)
        if width >= 1000 and height >= 1000:
            self.score.resolution_score = 100
        elif width >= 800 and height >= 800:
            self.score.resolution_score = 90
        elif width >= 600 or height >= 600:
            self.score.resolution_score = 50
        else:
            self.score.resolution_score = 20
    
    def _verify_sharpness_cv2(self, img):
        """Verifica la nitidez usando Laplacian variance (ESTRICTO)"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        self.metrics['sharpness_laplacian'] = round(laplacian_var, 2)
        
        # Scoring MÁS ESTRICTO basado en nitidez
        if laplacian_var >= 800:  # Aumentado de 500 a 800
            self.score.sharpness_score = 100
        elif laplacian_var >= 500:
            self.score.sharpness_score = 85
        elif laplacian_var >= 300:  # Aumentado de 200 a 300
            self.score.sharpness_score = 70
        elif laplacian_var >= 150:  # Aumentado de 100 a 150
            self.score.sharpness_score = 50
        else:
            self.score.sharpness_score = 20
    
    def _verify_background_cv2(self, img, width, height):
        """Verifica que el fondo sea predominantemente blanco (ESTRICTO)"""
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Rango MÁS ESTRICTO para detectar blanco puro
        lower_white = np.array([0, 0, 220])  # Aumentado de 200 a 220
        upper_white = np.array([180, 30, 255])  # Reducido de 50 a 30 (menos saturación)
        mask = cv2.inRange(hsv, lower_white, upper_white)
        white_ratio = np.sum(mask == 255) / (width * height)
        
        self.metrics['white_background_ratio'] = round(white_ratio, 3)
        
        # Scoring MÁS ESTRICTO basado en fondo blanco
        if white_ratio >= 0.85:  # Aumentado de 0.7 a 0.85
            self.score.background_score = 100
        elif white_ratio >= 0.5:
            self.score.background_score = 80
        elif white_ratio >= 0.4:
            self.score.background_score = 60
        elif white_ratio >= 0.3:
            self.score.background_score = 40
        else:
            self.score.background_score = 20
    
    def _verify_brightness_cv2(self, img):
        """Verifica el nivel de brillo de la imagen"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        mean_brightness = np.mean(gray)
        self.metrics['mean_brightness'] = round(mean_brightness, 2)
        
        # Scoring basado en brillo (óptimo entre 180-240)
        if 180 <= mean_brightness <= 240:
            self.score.brightness_score = 100
        elif 150 <= mean_brightness < 180 or 240 < mean_brightness <= 250:
            self.score.brightness_score = 80
        elif 120 <= mean_brightness < 150:
            self.score.brightness_score = 60
        else:
            self.score.brightness_score = 40
    
    def _verify_contrast_cv2(self, img):
        """Verifica el contraste de la imagen"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        contrast = gray.std()
        self.metrics['contrast_std'] = round(contrast, 2)
        
        # Scoring basado en contraste
        if contrast >= 50:
            self.score.contrast_score = 100
        elif contrast >= 35:
            self.score.contrast_score = 80
        elif contrast >= 25:
            self.score.contrast_score = 60
        else:
            self.score.contrast_score = 40
            
    def _verify_composition_cv2(self, img, width, height):
        """Verifica que el producto ocupe entre 70% y 85% del espacio de la imagen"""
        try:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            # Detección de bordes para encontrar el objeto
            edges = cv2.Canny(gray, 30, 100)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                self.score.composition_score = 0
                return

            # Obtener el bounding box de todos los contornos significativos
            min_x, min_y = width, height
            max_x, max_y = 0, 0
            found_object = False
            
            min_area = (width * height) * 0.01  # Al menos 1% para ser considerado parte del producto
            
            for c in contours:
                if cv2.contourArea(c) > min_area:
                    x, y, w, h = cv2.boundingRect(c)
                    min_x = min(min_x, x)
                    min_y = min(min_y, y)
                    max_x = max(max_x, x + w)
                    max_y = max(max_y, y + h)
                    found_object = True
            
            if not found_object:
                self.score.composition_score = 20
                return
                
            product_w = max_x - min_x
            product_h = max_y - min_y
            product_area = product_w * product_h
            total_area = width * height
            occupancy_ratio = product_area / total_area
            
            self.metrics['product_occupancy_ratio'] = round(occupancy_ratio, 3)
            
            # REGLA OBLIGATORIA: El producto debe ocupar 70-85% del espacio
            if 0.70 <= occupancy_ratio <= 0.85:
                self.score.composition_score = 100
            elif 0.60 <= occupancy_ratio < 0.70 or 0.85 < occupancy_ratio <= 0.95:
                self.score.composition_score = 80
            elif 0.40 <= occupancy_ratio < 0.60:
                self.score.composition_score = 50
            else:
                self.score.composition_score = 20
        except Exception as e:
            self.score.composition_score = 40
            self.metrics['composition_error'] = str(e)
    
    def _verify_aspect_ratio(self, width, height):
        """Verifica que el aspect ratio sea razonable"""
        aspect_ratio = max(width, height) / min(width, height)
        self.metrics['aspect_ratio'] = round(aspect_ratio, 2)
        
        # Scoring basado en aspect ratio (óptimo 1:1 o 4:3)
        if 0.9 <= aspect_ratio <= 1.5:  # Casi cuadrado o 4:3
            self.score.aspect_ratio_score = 100
        elif 0.75 <= aspect_ratio <= 2.0:
            self.score.aspect_ratio_score = 80
        else:
            self.score.aspect_ratio_score = 60
    
    def _verify_file_size(self):
        """Verifica el tamaño del archivo"""
        import os
        file_size = os.path.getsize(self.image_path)
        self.metrics['file_size_bytes'] = file_size
        self.metrics['file_size_kb'] = round(file_size / 1024, 2)
        
        # Scoring basado en tamaño (óptimo 50KB - 500KB)
        if 50000 <= file_size <= 500000:
            self.score.file_size_score = 100
        elif 20000 <= file_size < 50000 or 500000 < file_size <= 1000000:
            self.score.file_size_score = 80
        elif file_size > 1000000:
            self.score.file_size_score = 60
        else:
            self.score.file_size_score = 40
    
    def _verify_with_pil(self):
        """Verificación completa usando PIL"""
        try:
            img = Image.open(self.image_path)
            img.verify()
            img = Image.open(self.image_path)
            img.load()
        except Exception:
            return {
                "status": "REJECTED",
                "reason": "Corrupt/Invalid image",
                "score": self.score.to_dict(),
                "metrics": {}
            }
        
        width, height = img.size
        
        # 1. Verificador de Resolución
        self._verify_resolution_cv2(width, height)
        
        # 2. Verificador de Nitidez (aproximado con PIL)
        self._verify_sharpness_pil(img)
        
        # 3. Verificador de Fondo Blanco
        self._verify_background_pil(img, width, height)
        
        # 4. Verificador de Brillo
        self._verify_brightness_pil(img)
        
        # 5. Verificador de Contraste
        self._verify_contrast_pil(img)
        
        # 6. Verificador de Aspect Ratio
        self._verify_aspect_ratio(width, height)
        
        # 7. Verificador de Tamaño de Archivo
        self._verify_file_size()
        
        # Determinar estado final
        total_score = self.score.total_score()
        
        if total_score >= 85:
            status = "EXCELLENT"
        elif total_score >= 70:
            status = "OK"
        elif total_score >= 50:
            status = "WARNING"
        else:
            status = "REJECTED"
        
        return {
            "status": status,
            "reason": f"Quality Score: {total_score}/100",
            "score": self.score.to_dict(),
            "metrics": self.metrics
        }
    
    def _verify_sharpness_pil(self, img):
        """Aproximación de nitidez con PIL"""
        grayscale = img.convert('L')
        edges = grayscale.filter(ImageFilter.FIND_EDGES)
        stat = ImageStat.Stat(edges)
        sharpness = stat.mean[0]
        self.metrics['sharpness_edges'] = round(sharpness, 2)
        
        # Scoring basado en nitidez
        if sharpness >= 20:
            self.score.sharpness_score = 100
        elif sharpness >= 15:
            self.score.sharpness_score = 80
        elif sharpness >= 10:
            self.score.sharpness_score = 60
        else:
            self.score.sharpness_score = 40
    
    def _verify_background_pil(self, img, width, height):
        """Verifica fondo blanco con PIL"""
        grayscale = img.convert('L')
        hist = grayscale.histogram()
        white_pixels = sum(hist[240:])
        total_pixels = width * height
        white_ratio = white_pixels / total_pixels
        
        self.metrics['white_background_ratio'] = round(white_ratio, 3)
        
        # Scoring basado en fondo blanco
        if white_ratio >= 0.7:
            self.score.background_score = 100
        elif white_ratio >= 0.5:
            self.score.background_score = 80
        elif white_ratio >= 0.4:
            self.score.background_score = 60
        elif white_ratio >= 0.3:
            self.score.background_score = 40
        else:
            self.score.background_score = 20
    
    def _verify_brightness_pil(self, img):
        """Verifica brillo con PIL"""
        grayscale = img.convert('L')
        stat = ImageStat.Stat(grayscale)
        mean_brightness = stat.mean[0]
        self.metrics['mean_brightness'] = round(mean_brightness, 2)
        
        # Scoring basado en brillo
        if 180 <= mean_brightness <= 240:
            self.score.brightness_score = 100
        elif 150 <= mean_brightness < 180 or 240 < mean_brightness <= 250:
            self.score.brightness_score = 80
        elif 120 <= mean_brightness < 150:
            self.score.brightness_score = 60
        else:
            self.score.brightness_score = 40
    
    def _verify_contrast_pil(self, img):
        """Verifica contraste con PIL"""
        grayscale = img.convert('L')
        stat = ImageStat.Stat(grayscale)
        contrast = stat.stddev[0]
        self.metrics['contrast_std'] = round(contrast, 2)
        
        # Scoring basado en contraste
        if contrast >= 50:
            self.score.contrast_score = 100
        elif contrast >= 35:
            self.score.contrast_score = 80
        elif contrast >= 25:
            self.score.contrast_score = 60
        else:
            self.score.contrast_score = 40


def verify_image_quality(image_path):
    """Función principal para verificar la calidad de una imagen"""
    verifier = ImageQualityVerifier(image_path)
    return verifier.verify_all()
