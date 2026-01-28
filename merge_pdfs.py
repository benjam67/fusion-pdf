#!/usr/bin/env python3
"""
Script pour fusionner les PDFs par JOUR# dans les dossiers ACCES et SECU.
Les PDFs sont regroupés par JOUR# et triés par SITE# dans l'ordre numérique.
"""

import os
import re
from pathlib import Path
from pypdf import PdfWriter, PdfReader


def extract_jour_site(filename):
    """
    Extrait le numéro de JOUR et SITE depuis le nom de fichier.
    Retourne (jour_num, site_num) ou None si le pattern n'est pas trouvé.
    """
    # Pattern insensible à la casse pour JOUR#_SITE# ou JOUR#_Site#
    pattern = r'JOUR(\d+)_SITE(\d+)'
    match = re.search(pattern, filename, re.IGNORECASE)
    if match:
        jour_num = int(match.group(1))
        site_num = int(match.group(2))
        return (jour_num, site_num)
    return None


def group_pdfs_by_jour(directory):
    """
    Groupe les PDFs d'un dossier par JOUR# et trie par SITE#.
    Retourne un dictionnaire: {jour_num: [(site_num, filepath), ...]}
    """
    pdfs_by_jour = {}
    
    for filepath in Path(directory).glob('*.pdf'):
        filename = filepath.name
        result = extract_jour_site(filename)
        
        if result:
            jour_num, site_num = result
            if jour_num not in pdfs_by_jour:
                pdfs_by_jour[jour_num] = []
            pdfs_by_jour[jour_num].append((site_num, filepath))
    
    # Trier chaque groupe par numéro de SITE
    for jour_num in pdfs_by_jour:
        pdfs_by_jour[jour_num].sort(key=lambda x: x[0])
    
    return pdfs_by_jour


def merge_pdf_list(pdf_paths, output_path, progress_callback=None):
    """
    Fusionne une liste de PDFs dans un seul fichier.
    
    Args:
        pdf_paths: liste de chemins (Path ou str) vers les fichiers PDF à fusionner
        output_path: chemin (Path ou str) du fichier PDF de sortie
        progress_callback: fonction optionnelle appelée avec (current, total, filename) pour chaque PDF traité
    
    Returns:
        True si succès, False sinon
    
    Raises:
        Exception si erreur lors de la fusion
    """
    writer = PdfWriter()
    total = len(pdf_paths)
    
    for idx, pdf_path in enumerate(pdf_paths, 1):
        pdf_path = Path(pdf_path)
        try:
            if progress_callback:
                progress_callback(idx, total, pdf_path.name)
            
            reader = PdfReader(pdf_path)
            for page in reader.pages:
                writer.add_page(page)
        except Exception as e:
            error_msg = f"ERREUR lors de la lecture de {pdf_path.name}: {e}"
            if progress_callback:
                progress_callback(idx, total, error_msg)
            raise Exception(error_msg) from e
    
    # Écrire le PDF fusionné
    output_path = Path(output_path)
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
    
    return True


def merge_pdfs_for_jour(pdf_list, output_path):
    """
    Fusionne une liste de PDFs dans un seul fichier.
    pdf_list: liste de tuples (site_num, filepath)
    (Fonction conservée pour compatibilité avec le code existant)
    """
    pdf_paths = [filepath for _, filepath in pdf_list]
    return merge_pdf_list(pdf_paths, output_path)


def process_directory(directory_name, base_path):
    """
    Traite un dossier (ACCES ou SECU) et fusionne les PDFs par JOUR#.
    """
    directory_path = base_path / directory_name
    
    if not directory_path.exists():
        print(f"⚠️  Le dossier {directory_name} n'existe pas. Ignoré.")
        return
    
    print(f"\n📁 Traitement du dossier {directory_name}...")
    
    # Grouper les PDFs par JOUR#
    pdfs_by_jour = group_pdfs_by_jour(directory_path)
    
    if not pdfs_by_jour:
        print(f"  Aucun PDF trouvé dans {directory_name}.")
        return
    
    # Fusionner chaque groupe de JOUR#
    for jour_num in sorted(pdfs_by_jour.keys()):
        pdf_list = pdfs_by_jour[jour_num]
        output_filename = f"{directory_name}_JOUR{jour_num}.pdf"
        output_path = base_path / output_filename
        
        print(f"\n  Fusion de JOUR{jour_num} ({len(pdf_list)} fichier(s))...")
        merge_pdfs_for_jour(pdf_list, output_path)


def main():
    """
    Fonction principale: traite les dossiers ACCES et SECU.
    """
    # Chemin du dossier racine (où se trouve le script)
    base_path = Path(__file__).parent
    
    print("🚀 Début de la fusion des PDFs...")
    print(f"📂 Dossier de travail: {base_path}\n")
    
    # Traiter les deux dossiers
    process_directory("ACCES", base_path)
    process_directory("SECU", base_path)
    
    print("\n✅ Traitement terminé!")


if __name__ == "__main__":
    main()

