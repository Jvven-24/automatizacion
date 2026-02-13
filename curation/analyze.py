try:
    import cv2
    import numpy as np
    HAS_CV2 = True
except ImportError:
    HAS_CV2 = False
    try:
        from PIL import Image, ImageStat, ImageFile
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        HAS_PIL = True
    except ImportError:
        HAS_PIL = False

def analyze_image(image_path):
    if not HAS_CV2 and not HAS_PIL:
        return {"status": "ERROR", "reason": "No image library available (cv2 or PIL)"}

    try:
        if HAS_CV2:
            return analyze_with_cv2(image_path)
        else:
            return analyze_with_pil(image_path)
    except Exception as e:
        import traceback
        return {"status": "ERROR", "reason": f"{str(e)} : {traceback.format_exc()}"}

def analyze_with_cv2(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return {"status": "REJECTED", "reason": "Corrupt/Invalid (cv2 load failed)"}

    height, width, _ = img.shape
    
    if height < 300 or width < 300:
        return {"status": "REJECTED", "reason": "Low resolution (<300px)"}

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    if laplacian_var < 50:
         return {"status": "REJECTED", "reason": f"Blurry image (score: {int(laplacian_var)})"}

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower_white = np.array([0, 0, 200])
    upper_white = np.array([180, 50, 255])
    mask = cv2.inRange(hsv, lower_white, upper_white)
    white_ratio = np.sum(mask == 255) / (width * height)
    
    status = "OK"
    if white_ratio < 0.4:
        status = "WARNING"
    
    return {
        "status": status,
        "reason": f"Pass (White: {int(white_ratio*100)}%)",
        "metrics": {"white_ratio": white_ratio}
    }

def analyze_with_pil(image_path):
    try:
        try:
            img = Image.open(image_path)
            img.verify() # check header
            img = Image.open(image_path)
            img.load() # check content
        except Exception:
             return {"status": "REJECTED", "reason": "Corrupt/Invalid (PIL verify failed)"}

        width, height = img.size
        
        if height < 300 or width < 300:
            return {"status": "REJECTED", "reason": "Low resolution (<300px)"}

        grayscale = img.convert("L")
        hist = grayscale.histogram()
        if len(hist) < 256:
             return {"status": "REJECTED", "reason": "Histogram error"}
             
        white_pixels = sum(hist[240:])
        total_pixels = width * height
        white_ratio = white_pixels / total_pixels
        
        status = "OK"
        if white_ratio < 0.3:
            status = "WARNING"
            
        return {
            "status": status,
            "reason": f"Pass (White: {int(white_ratio*100)}%)",
            "metrics": {"white_ratio": white_ratio}
        }
    except Exception as e:
        return {"status": "REJECTED", "reason": f"Analysis Error: {str(e)}"}
