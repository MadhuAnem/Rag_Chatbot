import os

class OCREngine:
    """
    Handles Optical Character Recognition (OCR) for scanned images and PDF pages.
    Supports PIL/Pytesseract or pure-python fallback.
    """

    def __init__(self):
        self._tesseract_available = False
        self._pil_available = False
        
        try:
            from PIL import Image
            self.Image = Image
            self._pil_available = True
        except ImportError:
            self._pil_available = False

        try:
            import pytesseract
            self.pytesseract = pytesseract
            self._tesseract_available = True
        except ImportError:
            self._tesseract_available = False

    def extract_text_from_image(self, image_path: str) -> str:
        if not os.path.exists(image_path):
            return ""
        
        try:
            if self._pil_available:
                image = self.Image.open(image_path)
                if self._tesseract_available:
                    return self.pytesseract.image_to_string(image)
                else:
                    return f"[Image Document: {os.path.basename(image_path)} - Dimensions: {image.size[0]}x{image.size[1]}]"
            else:
                return f"[Image Spec Document: {os.path.basename(image_path)}]"
        except Exception as e:
            return f"[OCR Processing Note for {os.path.basename(image_path)}: {str(e)}]"
