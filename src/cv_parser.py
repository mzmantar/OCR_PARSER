"""
Module d'analyse spécialisé pour les CV bilingues français/anglais
"""
import re
from typing import List, Dict

class BilingualCVParser:
    def __init__(self):
        self.date_patterns = [
            r'\b(?:janv|févr|mars|avr|mai|juin|juil|août|sept|oct|nov|déc)\.?\s*\d{4}\b',
            r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\.?\s*\d{4}\b',
            r'\b\d{4}\s*[-–]\s*(?:présent|aujourd\'hui|actuel|present|today|current)\b',
            r'\b\d{4}\s*[-–]\s*\d{4}\b',
            r'\b\d{1,2}/\d{4}\b',
            r'\b(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+\d{4}\b',
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}\b'
        ]
        
        # Mots-clés bilingues pour les postes
        self.job_keywords = {
            'fr': ['responsable', 'ingénieur', 'développeur', 'manager', 'consultant', 
                  'technicien', 'analyste', 'chef de projet', 'directeur', 'spécialiste'],
            'en': ['manager', 'engineer', 'developer', 'consultant', 'technician',
                  'analyst', 'project manager', 'director', 'specialist']
        }
        
        # Mots-clés bilingues pour les formations
        self.education_keywords = {
            'fr': ['licence', 'master', 'bachelor', 'diplôme', 'université', 'école', 'doctorat'],
            'en': ['license', 'master', 'bachelor', 'degree', 'university', 'school', 'phd']
        }
    
    def parse_bilingual_cv(self, structured_data: Dict) -> Dict:
        """
        Analyse complète d'un CV bilingue
        """
        sections = structured_data.get('sections', {})
        language = structured_data.get('detected_language', 'fr')
        
        # Récupérer le texte complet pour fallback
        full_text = structured_data.get('full_text', '')
        if not full_text:
            full_text = '\n'.join(sections.values()) if sections else ''
        
        # Si les sections sont vides ou insuffisantes, utiliser le texte complet
        if not sections or len(sections) < 2:
            # Essayer d'extraire directement du texte complet
            return self._parse_from_full_text(full_text, language)
        
        return {
            'nom_complet': self._extract_name(sections, language, full_text),
            'intitule_poste': self._extract_job_title(sections, language, full_text),
            'contact': self._extract_contact_info(sections, language, full_text),
            'profil': self._extract_profile(sections, language, full_text),
            'experiences': self._extract_experiences(sections, language, full_text),
            'formations': self._extract_education(sections, language, full_text),
            'competences': self._extract_skills(sections, language, full_text),
            'langues': self._extract_languages(sections, language, full_text),
            'centres_interet': self._extract_interests(sections, language, full_text),
            'metadata': {
                'detected_language': language,
                'sections_found': list(sections.keys())
            }
        }
    
    def _parse_from_full_text(self, full_text: str, language: str) -> Dict:
        """
        Parse le CV directement depuis le texte complet si les sections ne sont pas détectées
        """
        lines = [line.strip() for line in full_text.split('\n') if line.strip()]
        
        return {
            'nom_complet': self._extract_name_from_text(lines, language),
            'intitule_poste': self._extract_job_title_from_text(lines, language),
            'contact': self._extract_contact_from_text(full_text, language),
            'profil': self._extract_profile_from_text(lines, language),
            'experiences': self._extract_experiences_from_text(lines, language),
            'formations': self._extract_education_from_text(lines, language),
            'competences': self._extract_skills_from_text(lines, language),
            'langues': self._extract_languages_from_text(lines, language),
            'centres_interet': self._extract_interests_from_text(lines, language),
            'metadata': {
                'detected_language': language,
                'sections_found': []
            }
        }
    
    def _extract_name(self, sections: Dict, language: str, full_text: str = "") -> str:
        """
        Extrait le nom complet (premières lignes généralement)
        """
        header_text = sections.get('header', '')
        if header_text:
            lines = header_text.split('\n')
            for line in lines[:3]:
                line = line.strip()
                # Filtre pour identifier le nom (pas de mots-clés, 2-4 mots)
                if (2 <= len(line.split()) <= 4 and 
                    not any(keyword in line.lower() for keyword in 
                           ['cv', 'curriculum', 'vitae', 'téléphone', 'phone', 'email', '@', 'adresse', 'address']) and
                    re.match(r'^[A-Za-zÀ-ÿ\s\-]+$', line)):
                    return line
        
        # Fallback: utiliser le texte complet
        if full_text:
            return self._extract_name_from_text(full_text.split('\n'), language)
        return ""
    
    def _extract_name_from_text(self, lines: List[str], language: str) -> str:
        """Extrait le nom depuis les premières lignes du texte"""
        # Chercher dans les premières lignes
        for line in lines[:5]:
            line = line.strip()
            # Si la ligne est très longue, essayer d'extraire le début
            if len(line) > 100:
                # Prendre les premiers mots (2-4 mots) qui semblent être un nom
                words = line.split()
                for i in range(len(words) - 1):
                    potential_name = ' '.join(words[i:i+2])
                    if (re.match(r'^[A-Za-zÀ-ÿ\s\-]+$', potential_name) and
                        not any(keyword in potential_name.lower() for keyword in 
                               ['cv', 'curriculum', 'vitae', 'téléphone', 'phone', 'email', '@', 'adresse', 'address'])):
                        return potential_name
            
            # Ligne normale
            if (2 <= len(line.split()) <= 4 and 
                not any(keyword in line.lower() for keyword in 
                       ['cv', 'curriculum', 'vitae', 'téléphone', 'phone', 'email', '@', 'adresse', 'address', 'responsable', 'ingénieur', 'commercial']) and
                re.match(r'^[A-Za-zÀ-ÿ\s\-]+$', line)):
                return line
        
        # Si aucune ligne ne correspond, essayer d'extraire depuis la première ligne longue
        if lines and len(lines[0]) > 50:
            first_line = lines[0]
            # Chercher un pattern de nom (2-3 mots en majuscules ou avec majuscule initiale)
            name_pattern = r'\b([A-ZÀ-Ÿ][a-zà-ÿ]+(?:\s+[A-ZÀ-Ÿ][a-zà-ÿ]+){1,2})\b'
            match = re.search(name_pattern, first_line)
            if match:
                potential_name = match.group(1)
                if not any(keyword in potential_name.lower() for keyword in 
                          ['responsable', 'commercial', 'ingénieur', 'manager', 'directeur']):
                    return potential_name
        
        return ""
    
    def _extract_job_title(self, sections: Dict, language: str, full_text: str = "") -> str:
        """
        Extrait l'intitulé du poste recherché/actuel
        """
        header_text = sections.get('header', '')
        if header_text:
            lines = header_text.split('\n')
            for i, line in enumerate(lines):
                line_lower = line.lower()
                # Cherche après le nom ou contient des mots-clés de poste
                relevant_keywords = (self.job_keywords['fr'] + self.job_keywords['en'] 
                                   if language == 'mixed' else self.job_keywords.get(language, []))
                
                if (i > 0 or any(keyword in line_lower for keyword in relevant_keywords)):
                    return line.strip()
        
        # Fallback: chercher dans le profil
        profil_text = sections.get('profil', '')
        if profil_text:
            lines = profil_text.split('\n')
            relevant_keywords = (self.job_keywords['fr'] + self.job_keywords['en'] 
                               if language == 'mixed' else self.job_keywords.get(language, []))
            
            for line in lines:
                if any(keyword in line.lower() for keyword in relevant_keywords):
                    return line.strip()
        
        # Fallback: utiliser le texte complet
        if full_text:
            return self._extract_job_title_from_text(full_text.split('\n'), language)
        return ""
    
    def _extract_job_title_from_text(self, lines: List[str], language: str) -> str:
        """Extrait le titre du poste depuis le texte"""
        relevant_keywords = (self.job_keywords['fr'] + self.job_keywords['en'] 
                           if language == 'mixed' else self.job_keywords.get(language, []))
        
        all_text = ' '.join(lines[:15])  # Chercher dans les premières lignes
        
        # Pattern 1: Chercher "Responsable commercial" ou similaire après le nom
        # Pattern: "Nom Poste" où Poste commence par un mot-clé
        for keyword in relevant_keywords:
            # Chercher le pattern: mot-clé suivi de 1-3 mots (ex: "Responsable commercial")
            pattern = rf'\b({keyword}(?:\s+[A-ZÀ-Ÿ][a-zà-ÿ]+){{0,2}})\b'
            matches = list(re.finditer(pattern, all_text, re.IGNORECASE))
            for match in matches:
                poste = match.group(1).strip()
                # Vérifier que ce n'est pas dans une expérience (pas de "Société" juste après)
                end_pos = match.end()
                next_50_chars = all_text[end_pos:end_pos+50]
                if ', Société' not in next_50_chars and ', Company' not in next_50_chars:
                    # Vérifier que ce n'est pas dans le profil (chercher "Profil" avant)
                    start_pos = match.start()
                    prev_100_chars = all_text[max(0, start_pos-100):start_pos]
                    if 'profil' not in prev_100_chars.lower() or 'expérience' in prev_100_chars.lower():
                        # C'est probablement le poste principal
                        # Nettoyer le poste
                        poste = re.sub(r'\s+(Informations|personnelles|Profil|Expérience).*$', '', poste, flags=re.IGNORECASE)
                        if len(poste.split()) <= 5:
                            return poste.strip()
        
        # Pattern 2: Chercher dans les premières lignes après le nom
        for i, line in enumerate(lines[:5]):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in relevant_keywords):
                # Si la ligne contient "Société" ou "Company", c'est probablement une expérience
                if not any(indicator in line for indicator in [', Société', ', Company']):
                    # Extraire juste le poste (avant toute virgule ou autre séparateur)
                    poste = line.split(',')[0].strip()
                    # Nettoyer
                    poste = re.sub(r'^(Informations personnelles|Profil|Expérience)[\s:]*', '', poste, flags=re.IGNORECASE)
                    poste = re.sub(r'\s+(Informations|personnelles|Profil|Expérience).*$', '', poste, flags=re.IGNORECASE)
                    if poste and len(poste.split()) <= 5:
                        return poste.strip()
        
        return ""
    
    def _extract_contact_info(self, sections: Dict, language: str, full_text: str = "") -> Dict:
        """
        Extrait les informations de contact
        """
        contact_text = ""
        
        # Chercher dans les sections d'informations personnelles
        if 'informations' in sections:
            contact_text = sections['informations']
        elif sections:
            # Fallback: chercher dans tout le texte des sections
            all_text = ' '.join(sections.values())
            contact_text = all_text
        else:
            # Utiliser le texte complet
            contact_text = full_text
        
        # Téléphone (patterns internationaux)
        phone_patterns = [
            r'[\+]?[\(]?[\d\s\-\.\(\)]{10,}',  # Standard
            r'\b\d{2}[\s\.]?\d{2}[\s\.]?\d{2}[\s\.]?\d{2}[\s\.]?\d{2}\b',  # Français
            r'\b\d{3}[\s\-]?\d{3}[\s\-]?\d{4}\b'  # International
        ]
        
        telephone = ""
        for pattern in phone_patterns:
            phone_match = re.search(pattern, contact_text)
            if phone_match:
                telephone = phone_match.group().strip()
                break
        
        # Email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, contact_text)
        email = email_match.group() if email_match else ""
        
        # Adresse
        adresse = self._extract_address(contact_text, language)
        
        return {
            'telephone': telephone,
            'email': email,
            'adresse': adresse
        }
    
    def _extract_address(self, text: str, language: str) -> str:
        """
        Extrait l'adresse postale selon la langue
        """
        # Patterns pour les adresses françaises
        fr_address_patterns = [
            r'\d{1,4}\s*(?:rue|avenue|boulevard|bd|av|allée|impasse|place|route)\s+[A-Za-zÀ-ÿ\s\-]+\s*\d{5}\s+[A-Za-zÀ-ÿ\s\-]+',
            r'\d{1,4}\s+[A-Za-zÀ-ÿ\s\-]+\s*\d{5}\s+[A-Za-zÀ-ÿ\s\-]+',
            r'\d{5}\s+[A-Za-zÀ-ÿ\s\-]+'  # Code postal + ville
        ]
        
        # Patterns pour les adresses anglaises/internationales
        en_address_patterns = [
            r'\d{1,4}\s*(?:street|avenue|boulevard|road|lane|drive)\s+[A-Za-z\s\-]+\s*[A-Z]{2}\s*\d{5}',
            r'\d{1,4}\s+[A-Za-z\s\-]+\s*[A-Z]{2}\s*\d{5}'
        ]
        
        patterns = fr_address_patterns + en_address_patterns
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group().strip()
        
        return ""
    
    def _extract_profile(self, sections: Dict, language: str, full_text: str = "") -> str:
        """Extrait le profil/objectif"""
        profil = sections.get('profil', '')
        if not profil and full_text:
            return self._extract_profile_from_text(full_text.split('\n'), language)
        return profil
    
    def _extract_profile_from_text(self, lines: List[str], language: str) -> str:
        """Extrait le profil depuis le texte"""
        profile_keywords = ['profil', 'à propos', 'résumé', 'objectif', 'profile', 'about', 'summary']
        all_text = ' '.join(lines)
        
        # Chercher le mot-clé "Profil" suivi du texte jusqu'à "Expérience professionnelle"
        for keyword in profile_keywords:
            # Pattern amélioré: cherche "Profil" suivi du texte jusqu'à "Expérience" ou "Adresse"
            pattern = rf'\b{keyword}\b[\s:]*([^\.]+(?:\.[^\.]+)*)'
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                profile_text = match.group(1).strip()
                # Nettoyer (enlever les sections suivantes)
                profile_text = re.sub(r'\s*(Expérience professionnelle|Expérience|Formation|Compétence|Langue|Centre|Adresse|Email|Téléphone).*$', '', profile_text, flags=re.IGNORECASE)
                # Nettoyer aussi les mots-clés qui pourraient être collés
                profile_text = re.sub(r'^(Informations personnelles|Expérience)[\s:]*', '', profile_text, flags=re.IGNORECASE)
                # Limiter à environ 500 caractères
                if len(profile_text) > 500:
                    profile_text = profile_text[:500] + '...'
                # Nettoyer les espaces multiples
                profile_text = re.sub(r'\s+', ' ', profile_text).strip()
                if profile_text:
                    return profile_text
        
        return ""
    
    def _extract_experiences(self, sections: Dict, language: str, full_text: str = "") -> List[Dict]:
        """Extrait les expériences professionnelles"""
        experiences = []
        experience_text = sections.get('experience', '')
        
        if not experience_text and full_text:
            return self._extract_experiences_from_text(full_text.split('\n'), language)
        
        if not experience_text:
            return experiences
        
        # Séparateurs bilingues
        company_indicators = [' chez ', ' at ', ' - ', ', ']
        lines = [line.strip() for line in experience_text.split('\n') if line.strip()]
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            if self._is_experience_header(line, language):
                experience = {
                    'poste': '',
                    'entreprise': '',
                    'lieu': '',
                    'periode': '',
                    'details': []
                }
                
                experience = self._parse_experience_line(line, experience, language)
                
                # Vérifier la ligne suivante pour la période
                if i + 1 < len(lines) and self._contains_date(lines[i + 1]):
                    experience['periode'] = lines[i + 1]
                    i += 1
                
                # Collecter les détails (puces)
                i += 1
                while i < len(lines) and self._is_bullet_point(lines[i]):
                    experience['details'].append(lines[i].lstrip('-•· ').strip())
                    i += 1
                
                experiences.append(experience)
            else:
                i += 1
        
        return experiences
    
    def _is_experience_header(self, line: str, language: str) -> bool:
        """Détermine si une ligne est un en-tête d'expérience"""
        relevant_keywords = (self.job_keywords['fr'] + self.job_keywords['en'] 
                           if language == 'mixed' else self.job_keywords.get(language, []))
        
        line_lower = line.lower()
        has_job_keywords = any(keyword in line_lower for keyword in relevant_keywords)
        has_company_indicators = any(indicator in line for indicator in [' chez ', ' at ', ', Société', ', Company', 'Société', 'Company'])
        
        # Pattern: "Poste, Entreprise" ou "Poste chez Entreprise"
        if has_job_keywords and has_company_indicators:
            return True
        
        # Pattern: "Poste, Entreprise, Lieu" (au moins 2 virgules avec mots-clés de poste)
        if has_job_keywords and line.count(',') >= 2:
            return True
        
        return False
    
    def _contains_date(self, line: str) -> bool:
        """Vérifie si une ligne contient une date"""
        # Patterns normaux
        if any(re.search(pattern, line, re.IGNORECASE) for pattern in self.date_patterns):
            return True
        # Pattern pour OCR qui peut produire "2OXX" au lieu de "20XX"
        if re.search(r'(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+[2O0][XO0-9]{3}', line, re.IGNORECASE):
            return True
        return False
    
    def _is_bullet_point(self, line: str) -> bool:
        """Vérifie si une ligne est une puce"""
        return line.strip().startswith(('-', '•', '·'))
    
    def _parse_experience_line(self, line: str, experience: Dict, language: str) -> Dict:
        """Parse une ligne d'expérience pour extraire poste et entreprise"""
        # Nettoyer la ligne (enlever les mots-clés de section qui pourraient être collés)
        line = re.sub(r'^(Expérience professionnelle|Experience|Emploi|Carrière)[\s:]*', '', line, flags=re.IGNORECASE)
        line = line.strip()
        
        # Patterns bilingues
        if ' chez ' in line:
            parts = line.split(' chez ', 1)
            experience['poste'] = parts[0].strip()
            # Nettoyer l'entreprise (enlever le lieu si présent)
            entreprise = parts[1].strip()
            if ', ' in entreprise:
                entreprise_parts = entreprise.split(', ')
                experience['entreprise'] = entreprise_parts[0].strip()
                if len(entreprise_parts) > 1:
                    experience['lieu'] = ', '.join(entreprise_parts[1:]).strip()
            else:
                experience['entreprise'] = entreprise
        elif ' at ' in line:
            parts = line.split(' at ', 1)
            experience['poste'] = parts[0].strip()
            entreprise = parts[1].strip()
            if ', ' in entreprise:
                entreprise_parts = entreprise.split(', ')
                experience['entreprise'] = entreprise_parts[0].strip()
                if len(entreprise_parts) > 1:
                    experience['lieu'] = ', '.join(entreprise_parts[1:]).strip()
            else:
                experience['entreprise'] = entreprise
        elif ', ' in line:
            # Pattern: "Poste, Entreprise, Lieu" ou "Poste, Entreprise"
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 1:
                # La première partie est toujours le poste
                experience['poste'] = parts[0]
            if len(parts) >= 2:
                # La deuxième partie est l'entreprise
                experience['entreprise'] = parts[1]
                if len(parts) >= 3:
                    # Les parties suivantes sont le lieu
                    experience['lieu'] = ', '.join(parts[2:])
        else:
            experience['poste'] = line.strip()
        
        return experience
    
    def _extract_education(self, sections: Dict, language: str, full_text: str = "") -> List[Dict]:
        """Extrait les formations"""
        formations = []
        education_text = sections.get('formation', '')
        
        if not education_text and full_text:
            return self._extract_education_from_text(full_text.split('\n'), language)
        
        if not education_text:
            return formations
        
        lines = [line.strip() for line in education_text.split('\n') if line.strip()]
        relevant_keywords = (self.education_keywords['fr'] + self.education_keywords['en'] 
                           if language == 'mixed' else self.education_keywords.get(language, []))
        
        for line in lines:
            if any(keyword in line.lower() for keyword in relevant_keywords):
                formation = {
                    'diplome': line,
                    'etablissement': '',
                    'lieu': '',
                    'periode': ''
                }
                formations.append(formation)
        
        return formations
    
    def _extract_skills(self, sections: Dict, language: str, full_text: str = "") -> List[str]:
        """Extrait les compétences"""
        skills_text = sections.get('competences', '')
        if not skills_text and full_text:
            return self._extract_skills_from_text(full_text.split('\n'), language)
        if not skills_text:
            return []
        
        skills = []
        lines = skills_text.split('\n')
        
        for line in lines:
            # Séparation par virgules, points, ou tirets
            line_skills = re.split(r'[,•\-]', line)
            for skill in line_skills:
                skill_clean = skill.strip()
                if skill_clean and len(skill_clean) > 2:
                    skills.append(skill_clean)
        
        return skills
    
    def _extract_languages(self, sections: Dict, language: str, full_text: str = "") -> List[str]:
        """Extrait les langues"""
        langues_text = sections.get('langues', '')
        if not langues_text and full_text:
            return self._extract_languages_from_text(full_text.split('\n'), language)
        if not langues_text:
            return []
        
        langues = []
        lines = langues_text.split('\n')
        
        # Mots-clés pour les langues
        language_keywords = {
            'fr': ['français', 'anglais', 'espagnol', 'allemand', 'italien', 'natif', 'courant'],
            'en': ['french', 'english', 'spanish', 'german', 'italian', 'native', 'fluent']
        }
        
        relevant_keywords = (language_keywords['fr'] + language_keywords['en'] 
                           if language == 'mixed' else language_keywords.get(language, []))
        
        for line in lines:
            line_clean = line.strip()
            if line_clean and any(keyword in line_clean.lower() for keyword in relevant_keywords):
                langues.append(line_clean)
        
        return langues
    
    def _extract_interests(self, sections: Dict, language: str, full_text: str = "") -> List[str]:
        """Extrait les centres d'intérêt"""
        interests_text = sections.get('centres_interet', '')
        if not interests_text and full_text:
            return self._extract_interests_from_text(full_text.split('\n'), language)
        if not interests_text:
            return []
        
        interests = []
        lines = interests_text.split('\n')
        
        for line in lines:
            line_clean = line.strip().lstrip('-•· ')
            if line_clean:
                interests.append(line_clean)
        
        return interests
    
    def _extract_contact_from_text(self, full_text: str, language: str) -> Dict:
        """Extrait les informations de contact depuis le texte complet"""
        return self._extract_contact_info({}, language, full_text)
    
    def _extract_experiences_from_text(self, lines: List[str], language: str) -> List[Dict]:
        """Extrait les expériences depuis le texte complet"""
        experiences = []
        experience_keywords = ['expérience professionnelle', 'expérience', 'experience', 'emploi', 'carrière', 'work', 'employment', 'career']
        
        # Si les lignes sont très longues, essayer de les diviser par des patterns
        all_text = ' '.join(lines)
        
        # Pattern amélioré pour trouver les expériences : "Poste, Société, Lieu" suivi d'une date
        # Exemple: "Responsable commercial, Société ABC, Ville, Pays janvier 20XX Présent"
        # Note: OCR peut produire "2OXX" au lieu de "20XX", donc on accepte les deux
        # Pattern plus précis: cherche "Poste, Société ABC" ou "Poste, Société XYZ"
        relevant_keywords = (self.job_keywords['fr'] + self.job_keywords['en'] 
                           if language == 'mixed' else self.job_keywords.get(language, []))
        job_keywords_pattern = '|'.join(re.escape(kw) for kw in relevant_keywords)
        
        # Pattern amélioré: cherche spécifiquement "Poste, Société ABC/XYZ" suivi d'une date
        # Pattern plus flexible pour capturer "Poste, Société ABC" ou "Poste, Société XYZ"
        experience_pattern = rf'((?:{job_keywords_pattern})[^,]{0,50}),\s*(Société\s+[A-Z]{2,})(?:,\s*([^,]+))?\s+((?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)\s+[2O0]{{1}}[XO0-9]{{3}}[\s\-]*(?:présent|aujourd\'hui|actuel|present|today|current|décembre|december|[2O0]{{1}}[XO0-9]{{3}})?)'
        
        matches = list(re.finditer(experience_pattern, all_text, re.IGNORECASE))
        
        if matches:
            # Extraire les expériences depuis les matches
            for i, match in enumerate(matches):
                exp_post = match.group(1).strip()
                exp_company = match.group(2).strip()
                exp_location = match.group(3).strip() if match.lastindex >= 3 and match.group(3) else ''
                exp_period = match.group(4).strip() if match.lastindex >= 4 and match.group(4) else ''
                
                # Trouver la fin de cette expérience (début de la suivante ou section suivante)
                start_pos = match.end()
                if i + 1 < len(matches):
                    end_pos = matches[i + 1].start()
                else:
                    # Chercher la prochaine section
                    next_section = re.search(r'\b(Compétence|Langue|Centre|Formation|Skill|Language|Interest|Education)\b', all_text[start_pos:], re.IGNORECASE)
                    if next_section:
                        end_pos = start_pos + next_section.start()
                    else:
                        end_pos = len(all_text)
                
                exp_text = all_text[start_pos:end_pos]
                
                # Nettoyer le poste
                exp_post_clean = exp_post.strip()
                # Enlever les mots-clés de section qui pourraient être collés
                exp_post_clean = re.sub(r'^(Expérience professionnelle|Experience|Emploi|Carrière|Informations personnelles|Profil)[\s:]*', '', exp_post_clean, flags=re.IGNORECASE)
                # Enlever tout ce qui précède le premier mot-clé de poste
                for keyword in relevant_keywords:
                    if keyword.lower() in exp_post_clean.lower():
                        idx = exp_post_clean.lower().find(keyword.lower())
                        if idx > 0:
                            exp_post_clean = exp_post_clean[idx:].strip()
                        break
                # Nettoyer la fin
                exp_post_clean = re.sub(r'\s+(Informations|Profil|Expérience|Adresse|Email|Téléphone).*$', '', exp_post_clean, flags=re.IGNORECASE)
                
                # Construire l'expérience
                experience = {
                    'poste': exp_post_clean,
                    'entreprise': exp_company,
                    'lieu': exp_location if exp_location else 'Ville, Pays',
                    'periode': exp_period,
                    'details': []
                }
                
                # Extraire les détails (phrases qui commencent par des verbes d'action)
                action_verbs = ['diriger', 'développer', 'établir', 'négocier', 'préparer', 'gérer', 'présenter', 'collaborer', 'atteindre', 'assurer', 'résoudre']
                
                # Nettoyer le texte de l'expérience
                exp_text_clean = exp_text.strip()
                # Enlever les sections suivantes
                exp_text_clean = re.sub(r'\s*(Compétence|Langue|Formation|Centre|Adresse|Email|Téléphone|Skill|Language|Interest|Education).*$', '', exp_text_clean, flags=re.IGNORECASE)
                
                # Diviser par phrases (points, exclamations, ou majuscules suivies de verbes)
                detail_lines = re.split(r'[\.!?]\s+', exp_text_clean)
                for detail in detail_lines:
                    detail = detail.strip()
                    if detail and len(detail) > 15:
                        detail_lower = detail.lower()
                        # Filtrer les détails pertinents
                        if (not any(keyword in detail_lower for keyword in ['adresse', 'email', 'téléphone', 'address', 'phone', 'compétence', 'langue', 'formation', 'centre', 'société']) and
                            (any(verb in detail_lower for verb in action_verbs) or detail[0].isupper())):
                            # Nettoyer le détail
                            detail = re.sub(r'\s*(Compétence|Langue|Formation|Centre|Adresse|Email|Téléphone|Société).*$', '', detail, flags=re.IGNORECASE)
                            detail_clean = detail.strip()
                            if detail_clean and len(detail_clean) > 10:
                                experience['details'].append(detail_clean)
                
                if experience['poste']:
                    experiences.append(experience)
        
        # Si aucune expérience trouvée avec le pattern, essayer un pattern plus simple
        if not experiences:
            # Pattern plus simple: cherche "Poste, Société" suivi d'une date (même sans virgule exacte)
            simple_pattern = rf'((?:{job_keywords_pattern})[^,]{0,50}),\s*(Société\s+[A-Z]{{2,}})(?:,\s*([^,]+))?\s+((?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+[2O0]{{1}}[XO0-9]{{3}})'
            simple_matches = list(re.finditer(simple_pattern, all_text, re.IGNORECASE))
            
            if simple_matches:
                for i, match in enumerate(simple_matches):
                    exp_post = match.group(1).strip()
                    exp_company = match.group(2).strip()
                    exp_location = match.group(3).strip() if match.lastindex >= 3 and match.group(3) else ''
                    exp_period = match.group(4).strip() if match.lastindex >= 4 and match.group(4) else ''
                    
                    # Nettoyer le poste
                    exp_post_clean = re.sub(r'^(Expérience professionnelle|Experience|Emploi|Carrière|Informations personnelles|Profil)[\s:]*', '', exp_post, flags=re.IGNORECASE)
                    for keyword in relevant_keywords:
                        if keyword.lower() in exp_post_clean.lower():
                            idx = exp_post_clean.lower().find(keyword.lower())
                            if idx > 0:
                                exp_post_clean = exp_post_clean[idx:].strip()
                            break
                    exp_post_clean = re.sub(r'\s+(Informations|Profil|Expérience|Adresse|Email|Téléphone).*$', '', exp_post_clean, flags=re.IGNORECASE)
                    
                    experience = {
                        'poste': exp_post_clean,
                        'entreprise': exp_company,
                        'lieu': exp_location if exp_location else 'Ville, Pays',
                        'periode': exp_period,
                        'details': []
                    }
                    
                    # Extraire les détails
                    start_pos = match.end()
                    if i + 1 < len(simple_matches):
                        end_pos = simple_matches[i + 1].start()
                    else:
                        next_section = re.search(r'\b(Compétence|Langue|Centre|Formation|Skill|Language|Interest|Education)\b', all_text[start_pos:], re.IGNORECASE)
                        end_pos = start_pos + next_section.start() if next_section else len(all_text)
                    
                    exp_text = all_text[start_pos:end_pos]
                    exp_text_clean = re.sub(r'\s*(Compétence|Langue|Formation|Centre|Adresse|Email|Téléphone|Skill|Language|Interest|Education).*$', '', exp_text, flags=re.IGNORECASE)
                    
                    action_verbs = ['diriger', 'développer', 'établir', 'négocier', 'préparer', 'gérer', 'présenter', 'collaborer', 'atteindre', 'assurer', 'résoudre']
                    detail_lines = re.split(r'[\.!?]\s+', exp_text_clean)
                    for detail in detail_lines:
                        detail = detail.strip()
                        if detail and len(detail) > 15:
                            detail_lower = detail.lower()
                            if (not any(keyword in detail_lower for keyword in ['adresse', 'email', 'téléphone', 'address', 'phone', 'compétence', 'langue', 'formation', 'centre', 'société']) and
                                (any(verb in detail_lower for verb in action_verbs) or detail[0].isupper())):
                                detail_clean = re.sub(r'\s*(Compétence|Langue|Formation|Centre|Adresse|Email|Téléphone|Société).*$', '', detail, flags=re.IGNORECASE).strip()
                                if detail_clean and len(detail_clean) > 10:
                                    experience['details'].append(detail_clean)
                    
                    if experience['poste']:
                        experiences.append(experience)
        
        # Si toujours aucune expérience trouvée, utiliser la méthode originale
        if not experiences:
            i = 0
            while i < len(lines):
                line = lines[i]
                line_lower = line.lower()
                
                # Ignorer les lignes qui sont des titres de section
                if any(keyword in line_lower for keyword in experience_keywords) and len(line.split()) <= 3:
                    i += 1
                    continue
                
                # Détecter une ligne d'expérience (contient un poste et une entreprise)
                if self._is_experience_header(line, language):
                    experience = {
                        'poste': '',
                        'entreprise': '',
                        'lieu': '',
                        'periode': '',
                        'details': []
                    }
                    
                    experience = self._parse_experience_line(line, experience, language)
                    
                    # Vérifier la ligne suivante pour la période
                    if i + 1 < len(lines) and self._contains_date(lines[i + 1]):
                        experience['periode'] = lines[i + 1].strip()
                        i += 1
                    
                    # Collecter les détails
                    i += 1
                    details_collected = 0
                    while i < len(lines):
                        next_line = lines[i]
                        next_lower = next_line.lower()
                        
                        # Arrêter si on trouve une nouvelle expérience
                        if self._is_experience_header(next_line, language):
                            break
                        
                        # Arrêter si on trouve une nouvelle section
                        if any(keyword in next_lower for keyword in ['formation', 'éducation', 'compétence', 'langue', 'centre d', 'education', 'skill', 'language', 'interest']):
                            if len(next_line.split()) <= 3:
                                break
                        
                        # Ajouter comme détail
                        if self._is_bullet_point(next_line):
                            experience['details'].append(next_line.lstrip('-•· ').strip())
                            details_collected += 1
                        elif details_collected > 0 or (len(next_line) > 20 and not self._contains_date(next_line)):
                            experience['details'].append(next_line.strip())
                            details_collected += 1
                        elif self._contains_date(next_line) and not experience['periode']:
                            experience['periode'] = next_line.strip()
                            i += 1
                            continue
                        else:
                            if details_collected > 0:
                                break
                        
                        i += 1
                    
                    if experience['poste']:
                        experiences.append(experience)
                else:
                    i += 1
        
        return experiences
    
    def _extract_education_from_text(self, lines: List[str], language: str) -> List[Dict]:
        """Extrait les formations depuis le texte complet"""
        formations = []
        education_keywords = ['formation', 'éducation', 'études', 'diplôme', 'education', 'training', 'degree']
        relevant_keywords = (self.education_keywords['fr'] + self.education_keywords['en'] 
                           if language == 'mixed' else self.education_keywords.get(language, []))
        
        in_education = False
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Détecter le début de la section éducation
            if any(keyword in line_lower for keyword in education_keywords) and len(line.split()) <= 3:
                in_education = True
                continue
            
            if in_education:
                # Arrêter si on trouve une autre section
                if any(keyword in line_lower for keyword in ['compétence', 'langue', 'intérêt', 'skill', 'language', 'interest']):
                    break
                
                if any(keyword in line_lower for keyword in relevant_keywords):
                    formation = {
                        'diplome': line,
                        'etablissement': '',
                        'lieu': '',
                        'periode': ''
                    }
                    # Essayer d'extraire la période de la ligne suivante
                    if i + 1 < len(lines) and self._contains_date(lines[i + 1]):
                        formation['periode'] = lines[i + 1]
                    formations.append(formation)
        
        return formations
    
    def _extract_skills_from_text(self, lines: List[str], language: str) -> List[str]:
        """Extrait les compétences depuis le texte complet"""
        skills = []
        skills_keywords = ['compétence', 'compétences', 'savoir-faire', 'skill', 'skills', 'competency']
        all_text = ' '.join(lines)
        
        # Chercher la section compétences
        for keyword in skills_keywords:
            pattern = rf'\b{keyword}\b[\s:]*([^\.]+(?:\.[^\.]+)*)'
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                skills_text = match.group(1).strip()
                # Arrêter à la prochaine section
                skills_text = re.sub(r'\s*(Langue|Centre|Formation|Language|Interest|Education).*$', '', skills_text, flags=re.IGNORECASE)
                # Nettoyer
                skills_text = re.sub(r'\s*(Société|Company|Ville|Pays).*$', '', skills_text, flags=re.IGNORECASE)
                # Séparer les compétences
                skill_items = re.split(r'[,•\-;]', skills_text)
                for skill in skill_items:
                    skill_clean = skill.strip().lstrip('-•· ')
                    # Filtrer les compétences valides
                    if (skill_clean and len(skill_clean) > 3 and len(skill_clean) < 50 and
                        not re.search(r'\d{4}', skill_clean) and  # Pas de dates
                        '@' not in skill_clean and  # Pas d'emails
                        'Société' not in skill_clean and  # Pas d'entreprises
                        'Ville' not in skill_clean and  # Pas de lieux
                        'janvier' not in skill_clean.lower()):  # Pas de dates
                        skills.append(skill_clean)
                break
        
        return skills[:15]  # Limiter à 15 compétences
    
    def _extract_languages_from_text(self, lines: List[str], language: str) -> List[str]:
        """Extrait les langues depuis le texte complet"""
        langues = []
        language_keywords = ['langue', 'langues', 'maîtrise', 'language', 'languages', 'linguistic']
        language_names = {
            'fr': ['français', 'anglais', 'espagnol', 'allemand', 'italien', 'portugais', 'arabe'],
            'en': ['french', 'english', 'spanish', 'german', 'italian', 'portuguese', 'arabic']
        }
        all_language_names = language_names['fr'] + language_names['en']
        all_text = ' '.join(lines)
        
        # Chercher la section langues
        for keyword in language_keywords:
            pattern = rf'\b{keyword}\b[\s:]*([^\.]+(?:\.[^\.]+)*)'
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                lang_text = match.group(1).strip()
                # Arrêter à la prochaine section
                lang_text = re.sub(r'\s*(Centre|Formation|Compétence|Interest|Education|Skill).*$', '', lang_text, flags=re.IGNORECASE)
                # Nettoyer
                lang_text = re.sub(r'\s*(Société|Company|Ville|Pays|Gérer|Présenter|Négocier).*$', '', lang_text, flags=re.IGNORECASE)
                
                # Chercher les noms de langues
                for lang_name in all_language_names:
                    if lang_name in lang_text.lower():
                        # Extraire la langue avec son niveau si présent
                        lang_pattern = rf'({lang_name}[^,\n]*(?:\([^)]+\))?)'
                        lang_matches = re.finditer(lang_pattern, lang_text, re.IGNORECASE)
                        for lang_match in lang_matches:
                            lang_item = lang_match.group(1).strip()
                            # Nettoyer
                            lang_item = re.sub(r'\s+(Gérer|Présenter|Négocier|Société|Ville|Pays).*$', '', lang_item, flags=re.IGNORECASE)
                            if lang_item and lang_item not in langues and len(lang_item) < 50:
                                langues.append(lang_item)
                break
        
        return langues[:10]  # Limiter à 10 langues
    
    def _extract_interests_from_text(self, lines: List[str], language: str) -> List[str]:
        """Extrait les centres d'intérêt depuis le texte complet"""
        interests = []
        interest_keywords = ['intérêt', 'intérêts', 'centre d\'intérêt', 'centre dintérêt', 'loisir', 'activité', 
                           'interest', 'interests', 'hobby', 'hobbies', 'activity']
        all_text = ' '.join(lines)
        
        # Chercher la section centres d'intérêt
        for keyword in interest_keywords:
            pattern = rf'\b{keyword}\b[\s:]*([^\.]+(?:\.[^\.]+)*)'
            match = re.search(pattern, all_text, re.IGNORECASE)
            if match:
                interests_text = match.group(1).strip()
                # Arrêter à la prochaine section
                interests_text = re.sub(r'\s*(Formation|Compétence|Education|Skill).*$', '', interests_text, flags=re.IGNORECASE)
                # Nettoyer
                interests_text = re.sub(r'\s*(Société|Company|Ville|Pays|Gérer|Présenter|Négocier|Licence|Université).*$', '', interests_text, flags=re.IGNORECASE)
                
                # Séparer les intérêts
                interest_items = re.split(r'[,;]', interests_text)
                for interest in interest_items:
                    interest_clean = interest.strip().lstrip('-•· ')
                    # Filtrer les intérêts valides
                    if (interest_clean and len(interest_clean) > 2 and len(interest_clean) < 30 and
                        not re.search(r'\d{4}', interest_clean) and  # Pas de dates
                        '@' not in interest_clean and  # Pas d'emails
                        'Société' not in interest_clean and  # Pas d'entreprises
                        'Ville' not in interest_clean and  # Pas de lieux
                        'janvier' not in interest_clean.lower() and  # Pas de dates
                        'formation' not in interest_clean.lower()):  # Pas de formations
                        interests.append(interest_clean)
                break
        
        return interests[:10]  # Limiter à 10 intérêts