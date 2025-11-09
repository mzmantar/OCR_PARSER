"""
Module de nettoyage et structuration du texte pour CV bilingues
"""
import re
import string
from typing import List, Dict

class BilingualTextProcessor:
    def __init__(self):
        # Mots-clés des sections en français et anglais
        self.section_keywords = {
            'profil': {
                'fr': ['profil', 'à propos', 'résumé', 'objectif'],
                'en': ['profile', 'about', 'summary', 'objective']
            },
            'experience': {
                'fr': ['expérience professionnelle', 'expérience', 'emploi', 'carrière', 'expérience professionnelle :'],
                'en': ['work experience', 'experience', 'employment', 'career', 'professional experience']
            },
            'formation': {
                'fr': ['formation', 'éducation', 'études', 'diplômes', 'formation :'],
                'en': ['education', 'training', 'studies', 'degrees']
            },
            'competences': {
                'fr': ['compétence', 'compétences', 'savoirs-faires', 'compétences :'],
                'en': ['skills', 'competencies', 'abilities']
            },
            'langues': {
                'fr': ['langues', 'langue', 'maîtrise linguistique', 'langues :'],
                'en': ['languages', 'language', 'linguistic skills']
            },
            'centres_interet': {
                'fr': ['centre d’intérêt', 'centres d\'intérêt', 'intérêts', 'loisirs', 'activités', 'centre d’intérêt'],
                'en': ['interests', 'hobbies', 'activities']
            },
            'informations': {
                'fr': ['informations personnelles', 'contact', 'coordonnées', 'me contacter'],
                'en': ['personal information', 'contact', 'contact information', 'get in touch']
            },
            'certifications': {
                'fr': ['certifications', 'certification', 'certificats'],
                'en': ['certifications', 'certificate', 'credentials']
            }
        }
    
    def clean_ocr_text(self, ocr_results: List[dict]) -> str:
        """
        Nettoie et assemble le texte extrait par l'OCR
        """
        # Tri par position (haut vers bas, gauche vers droite)
        sorted_results = sorted(
            ocr_results,
            key=lambda x: (x['bbox'][0][1], x['bbox'][0][0])
        )
        
        # Assemblage du texte
        lines = []
        current_line = []
        current_y = None
        y_threshold = 20
        
        for result in sorted_results:
            text = result['text']
            y_pos = result['bbox'][0][1]
            
            if current_y is None or abs(y_pos - current_y) > y_threshold:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = []
                current_y = y_pos
            
            current_line.append(text)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        full_text = '\n'.join(lines)
        
        return self._apply_text_corrections(full_text)
    
    def _apply_text_corrections(self, text: str) -> str:
        """
        Applique des corrections de base
        """
        # Normalisation des espaces
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s+', '\n', text)
        
        return text.strip()
    
    def detect_document_language(self, text: str) -> str:
        """
        Détecte la langue principale du document
        """
        text_lower = text.lower()
        
        fr_indicators = sum(1 for section in self.section_keywords.values() 
                           for keyword in section['fr'] if keyword in text_lower)
        en_indicators = sum(1 for section in self.section_keywords.values() 
                           for keyword in section['en'] if keyword in text_lower)
        
        if fr_indicators > en_indicators:
            return 'fr'
        elif en_indicators > fr_indicators:
            return 'en'
        else:
            return 'mixed'  # Les deux langues présentes
    
    def extract_structured_sections(self, text: str, language: str = 'auto') -> Dict[str, str]:
        """
        Identifie les sections principales du CV en fonction de la langue détectée
        """
        if language == 'auto':
            language = self.detect_document_language(text)
        
        sections = {}
        lines = text.split('\n')
        
        current_section = 'header'
        section_content = []
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Vérifier si la ligne est un en-tête de section
            is_section_header = False
            for section_name, keywords in self.section_keywords.items():
                # Vérifier dans la langue détectée
                lang_keywords = keywords.get(language, [])
                if language == 'mixed':
                    # Si mixte, vérifier les deux langues
                    lang_keywords = keywords['fr'] + keywords['en']
                
                if any(keyword in line_lower for keyword in lang_keywords):
                    # Nouvelle section détectée
                    if current_section and section_content:
                        sections[current_section] = '\n'.join(section_content)
                    
                    current_section = section_name
                    section_content = []
                    is_section_header = True
                    break
            
            if not is_section_header and line.strip():
                section_content.append(line.strip())
        
        # Ajouter la dernière section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)
        
        # S'assurer qu'il y a au moins une section 'header' avec le texte complet si aucune section n'a été détectée
        if not sections:
            sections['header'] = text
        
        return {
            'sections': sections,
            'detected_language': language,
            'full_text': text  # Ajouter le texte complet pour le fallback
        }
    
    def normalize_section_names(self, sections: Dict[str, str], target_language: str = 'fr') -> Dict[str, str]:
        """
        Normalise les noms de sections selon la langue cible
        """
        normalized_sections = {}
        
        for section_name, content in sections.items():
            normalized_sections[section_name] = content
        
        return normalized_sections