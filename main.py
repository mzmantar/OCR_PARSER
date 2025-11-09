import argparse
import sys
import os
from typing import Dict, Any, List

# Import des modules bilingues
from src.document_loader import CVDocumentLoader
from src.image_preprocessor import CVImagePreprocessor
from src.ocr_engine import MultilingualOCREngine
from src.text_processor import BilingualTextProcessor
from src.cv_parser import BilingualCVParser
from src.json_exporter import BilingualJSONExporter


def analyze_cv(cv_file_path: str, output_dir: str = './output') -> Dict[str, Any]:
    """
    Analyse un CV (PDF/image) et extrait les données structurées en français et anglais
    """
    # Initialisation des composants bilingues
    loader = CVDocumentLoader()
    preprocessor = CVImagePreprocessor()
    ocr_engine = MultilingualOCREngine()
    text_processor = BilingualTextProcessor()
    cv_parser = BilingualCVParser()
    exporter = BilingualJSONExporter(output_dir)
    
    try:
        # 1. Chargement du document
        print("📄 Chargement du document...")
        document = loader.load_document(cv_file_path)
        if not document:
            raise RuntimeError("Le document est vide ou n'a pas pu être chargé.")
        
        # 2. Prétraitement des images
        print("🖼️  Prétraitement des images...")
        processed_images: List = [preprocessor.preprocess_image(img) for img in document]
        
        # 3. Extraction OCR avec détection de langue
        print("🔤 Extraction OCR et détection de langue...")
        ocr_data = ocr_engine.extract_text_with_language(processed_images[0])
        
        # Affichage des informations de langue détectée
        lang_info = ocr_data['language_info']
        print(f"🌐 Langue détectée: {lang_info['primary']} (FR: {lang_info['french']:.2f}, EN: {lang_info['english']:.2f})")
        
        # 4. Nettoyage et structuration du texte
        print("🧹 Nettoyage et structuration du texte...")
        full_text = text_processor.clean_ocr_text(ocr_data['ocr_results'])
        structured_data = text_processor.extract_structured_sections(full_text)
        
        # 5. Analyse sémantique bilingue
        print("📊 Analyse sémantique des données...")
        cv_data = cv_parser.parse_bilingual_cv(structured_data)
        
        # 6. Export des résultats
        print("💾 Export des données...")
        output_file = exporter.export_cv_data(cv_data)
        
        print(f"✅ Analyse terminée. Fichier exporté: {output_file}")
        return cv_data
        
    except Exception as e:
        raise RuntimeError(f"Erreur lors de l'analyse du CV: {str(e)}")


def analyze_multiple_cvs(cv_files: List[str], output_dir: str = './output') -> Dict[str, Dict[str, Any]]:
    """
    Analyse plusieurs CV en lot
    """
    results = {}
    
    for cv_file in cv_files:
        try:
            print(f"\n{'='*50}")
            print(f"Analyse du fichier: {os.path.basename(cv_file)}")
            print(f"{'='*50}")
            
            result = analyze_cv(cv_file, output_dir)
            results[cv_file] = result
            
        except Exception as e:
            print(f"❌ Erreur avec {cv_file}: {e}")
            results[cv_file] = {'error': str(e)}
    
    return results


def display_summary(structured_data: Dict[str, Any]):
    """
    Affiche un résumé des données extraites
    """
    print("\n" + "="*60)
    print("📋 RÉSUMÉ DE L'ANALYSE")
    print("="*60)
    
    # Informations de base
    print(f"👤 Nom complet: {structured_data.get('nom_complet', 'Non détecté')}")
    print(f"💼 Poste: {structured_data.get('intitule_poste', 'Non détecté')}")
    
    # Contact
    contact = structured_data.get('contact', {})
    print(f"📞 Téléphone: {contact.get('telephone', 'Non détecté')}")
    print(f"📧 Email: {contact.get('email', 'Non détecté')}")
    print(f"🏠 Adresse: {contact.get('adresse', 'Non détecté')}")
    
    # Statistiques
    print(f"💼 Expériences: {len(structured_data.get('experiences', []))}")
    print(f"🎓 Formations: {len(structured_data.get('formations', []))}")
    print(f"🛠️  Compétences: {len(structured_data.get('competences', []))}")
    print(f"🌐 Langues: {len(structured_data.get('langues', []))}")
    print(f"🎯 Centres d'intérêt: {len(structured_data.get('centres_interet', []))}")
    
    # Métadonnées de langue
    metadata = structured_data.get('metadata', {})
    print(f"🔤 Langue détectée: {metadata.get('detected_language', 'Inconnue')}")


def main():
    """
    Fonction principale avec interface en ligne de commande
    """
    parser = argparse.ArgumentParser(
        description="Analyse un CV (PDF / image) et exporte les données structurées en JSON - Support Français/Anglais"
    )
    parser.add_argument(
        "input", 
        nargs='?', 
        default=None, 
        help="Chemin du fichier CV (pdf, jpg, png, ...) ou répertoire contenant plusieurs CV"
    )
    parser.add_argument(
        "--output-dir", 
        "-o", 
        default="./output", 
        help="Répertoire de sortie pour les fichiers JSON (défaut: ./output)"
    )
    parser.add_argument(
        "--batch", 
        "-b", 
        action="store_true",
        help="Traiter tous les fichiers CV d'un répertoire"
    )
    parser.add_argument(
        "--summary", 
        "-s", 
        action="store_true",
        help="Afficher un résumé détaillé après l'analyse"
    )
    parser.add_argument(
        "--language-info", 
        "-l", 
        action="store_true",
        help="Afficher uniquement les informations de langue du document"
    )
    
    args = parser.parse_args()

    if args.input is None:
        print("Erreur: aucun fichier ou répertoire en entrée fourni.\n")
        parser.print_help()
        sys.exit(2)
    
    try:
        # Vérifier si le fichier/répertoire existe
        if not os.path.exists(args.input):
            print(f"Erreur: le chemin '{args.input}' n'existe pas.")
            sys.exit(1)
        
        # Mode analyse de langue uniquement
        if args.language_info:
            from src.ocr_engine import MultilingualOCREngine
            from src.document_loader import CVDocumentLoader
            from src.image_preprocessor import CVImagePreprocessor
            
            loader = CVDocumentLoader()
            preprocessor = CVImagePreprocessor()
            ocr_engine = MultilingualOCREngine()
            
            if os.path.isfile(args.input):
                document = loader.load_document(args.input)
                processed_images = [preprocessor.preprocess_image(img) for img in document]
                ocr_data = ocr_engine.extract_text_with_language(processed_images[0])
                lang_info = ocr_data['language_info']
                
                print(f"\n🌐 Analyse linguistique de: {os.path.basename(args.input)}")
                print(f"📍 Langue principale: {lang_info['primary']}")
                print(f"🇫🇷 Score français: {lang_info['french']:.2%}")
                print(f"🇬🇧 Score anglais: {lang_info['english']:.2%}")
                
            else:
                print("L'option --language-info nécessite un fichier, pas un répertoire.")
            return
        
        # Mode traitement par lot
        if args.batch and os.path.isdir(args.input):
            print(f"🔍 Analyse en lot du répertoire: {args.input}")
            supported_extensions = ['.pdf', '.jpg', '.jpeg', '.png', '.tiff', '.tif']
            cv_files = []
            
            for ext in supported_extensions:
                cv_files.extend([
                    os.path.join(args.input, f) for f in os.listdir(args.input) 
                    if f.lower().endswith(ext)
                ])
            
            if not cv_files:
                print("Aucun fichier CV trouvé dans le répertoire.")
                return
            
            print(f"📁 {len(cv_files)} fichiers CV trouvés")
            results = analyze_multiple_cvs(cv_files, args.output_dir)
            
            # Résumé du traitement par lot
            successful = sum(1 for r in results.values() if 'error' not in r)
            print(f"\n📊 BATCH TERMINÉ: {successful}/{len(cv_files)} analyses réussies")
            
        # Mode fichier unique
        elif os.path.isfile(args.input):
            structured_data = analyze_cv(args.input, args.output_dir)
            
            # Affichage du résumé si demandé
            if args.summary:
                display_summary(structured_data)
            else:
                # Affichage minimal
                print("\n✅ Analyse terminée avec succès!")
                print(f"👤 Nom: {structured_data.get('nom_complet', 'N/A')}")
                print(f"💼 Poste: {structured_data.get('intitule_poste', 'N/A')}")
                print(f"🌐 Langue: {structured_data.get('metadata', {}).get('detected_language', 'N/A')}")
        
        else:
            print(f"Erreur: '{args.input}' n'est ni un fichier ni un répertoire valide.")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Erreur lors de l'analyse : {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()