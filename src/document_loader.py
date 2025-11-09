"""
Module de chargement des documents CV standard
"""
import os
import fitz  # PyMuPDF
from PIL import Image
import io

class CVDocumentLoader:
    def __init__(self):
        self.supported_formats = ['.pdf', '.jpg', '.jpeg', '.png']
    
    def load_document(self, file_path):
        """
        Charge un document CV et le convertit en images
        """
        if file_path.lower().endswith('.pdf'):
            return self._pdf_to_images(file_path)
        else:
            return self._load_image(file_path)
    
    def _pdf_to_images(self, pdf_path):
        """
        Convertit un PDF en liste d'images en utilisant PyMuPDF (fitz)
        """
        try:
            # Ouvrir le document PDF
            pdf_document = fitz.open(pdf_path)
            images = []
            
            # Convertir chaque page en image
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                # Rendre la page en image avec un zoom de 300 DPI (300/72 = 4.17)
                mat = fitz.Matrix(300/72, 300/72)  # 300 DPI
                pix = page.get_pixmap(matrix=mat)
                
                # Convertir en PIL Image
                img_data = pix.tobytes("png")
                image = Image.open(io.BytesIO(img_data))
                images.append(image)
            
            pdf_document.close()
            return images
        except Exception as e:
            raise Exception(f"Erreur conversion PDF: {str(e)}")
    
    def _load_image(self, image_path):
        """
        Charge une image unique
        """
        try:
            image = Image.open(image_path)
            return [image]
        except Exception as e:
            raise Exception(f"Erreur chargement image: {str(e)}")