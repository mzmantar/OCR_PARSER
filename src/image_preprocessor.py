"""
Module de prétraitement d'images pour CV standard
"""
import cv2
import numpy as np
from PIL import Image

class CVImagePreprocessor:
    def __init__(self):
        self.preprocessing_steps = []
    
    def preprocess_image(self, image):
        """
        Applique une série de traitements pour améliorer la qualité OCR
        """
        # Conversion PIL to OpenCV
        if isinstance(image, Image.Image):
            opencv_image = np.array(image)
            opencv_image = cv2.cvtColor(opencv_image, cv2.COLOR_RGB2BGR)
        else:
            opencv_image = image.copy()
        
        # Pipeline de prétraitement standard
        processed = self._convert_to_grayscale(opencv_image)
        processed = self._denoise(processed)
        processed = self._enhance_contrast(processed)
        processed = self._binarize(processed)
        
        return processed
    
    def _convert_to_grayscale(self, image):
        """Conversion en niveaux de gris"""
        if len(image.shape) == 3:
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return image
    
    def _denoise(self, image):
        """Réduction du bruit"""
        return cv2.medianBlur(image, 3)
    
    def _enhance_contrast(self, image):
        """Amélioration du contraste"""
        return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(image)
    
    def _binarize(self, image):
        """Binarisation pour texte noir sur fond blanc"""
        _, binary = cv2.threshold(
            image, 0, 255, 
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
        return binary