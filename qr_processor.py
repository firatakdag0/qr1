import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image

def _decode_image_array(img_bgr, source_name):
    qr_results = []
    detector = cv2.QRCodeDetector()
    retval, decoded_info, points, straight_qrcode = detector.detectAndDecodeMulti(img_bgr)
    
    if retval:
        for info in decoded_info:
            if info:
                qr_results.append({
                    'source': source_name,
                    'data': info
                })
    return qr_results

def process_file_for_qrs(file_path):
    """
    Verilen dosyanın (PDF veya Resim) içindeki QR kodlarını okur.
    """
    qr_results = []
    
    try:
        # Uzantıya göre işlem yap
        if file_path.lower().endswith('.pdf'):
            doc = fitz.open(file_path)
            for page_num in range(len(doc)):
                page = doc[page_num]
                pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))
                
                img_array = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
                
                if pix.n == 4:
                    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGBA2BGR)
                elif pix.n == 3:
                    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                else:
                    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_GRAY2BGR)
                    
                results = _decode_image_array(img_bgr, f"Sayfa {page_num + 1}")
                qr_results.extend(results)
            doc.close()
            
        else:
            # Resim dosyası işlemi (Türkçe karakterli dizinlerde hata almamak için bytelar üzerinden okunur)
            with open(file_path, "rb") as f:
                chunk = f.read()
            chunk_arr = np.frombuffer(chunk, dtype=np.uint8)
            img_bgr = cv2.imdecode(chunk_arr, cv2.IMREAD_COLOR)
            
            if img_bgr is not None:
                results = _decode_image_array(img_bgr, "Resim Dosyası")
                qr_results.extend(results)
            else:
                return None, "Resim okunamadı veya desteklenmeyen format."
                
        return qr_results, None
    except Exception as e:
        return None, str(e)

def process_image_for_qrs(pil_image):
    """
    Ekrandan kırpılan PIL Image nesnesindeki QR kodlarını okur.
    """
    try:
        # PIL Image'i RGB yap, ardından NumPy array'e çevir
        img_rgb = pil_image.convert('RGB')
        img_array = np.array(img_rgb)
        
        # RGB'yi BGR'ye çevir (OpenCV formatı)
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
        
        qr_results = _decode_image_array(img_bgr, "Ekran Alıntısı")
        return qr_results, None
    except Exception as e:
        return None, str(e)
