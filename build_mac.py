#!/usr/bin/env python3
"""
Script pour créer l'application Mac (.app) avec PyInstaller.
"""

import subprocess
import sys
from pathlib import Path

def build_mac():
    """Crée l'application Mac."""
    script_dir = Path(__file__).parent
    gui_script = script_dir / "merge_pdfs_gui.py"
    
    if not gui_script.exists():
        print(f"Erreur: {gui_script} introuvable.")
        sys.exit(1)
    
    print("Construction de l'application Mac...")
    print("=" * 50)
    
    # Commande PyInstaller pour Mac
    cmd = [
        "pyinstaller",
        "--onefile",              # Un seul fichier exécutable
        "--windowed",             # Pas de console (mode GUI)
        "--name=MergePDF",        # Nom de l'application
        "--clean",                # Nettoyer le cache avant de construire
        str(gui_script)
    ]
    
    # Options supplémentaires optionnelles pour Mac
    # --icon=icon.icns             # Ajouter une icône personnalisée (.icns)
    # --add-data="data:data"       # Ajouter des données supplémentaires (Mac utilise :)
    
    try:
        subprocess.run(cmd, check=True)
        print("\n" + "=" * 50)
        print("✓ Construction terminée avec succès!")
        print(f"L'application se trouve dans: {script_dir / 'dist' / 'MergePDF.app'}")
        print("\nNote: Sur Mac, vous devrez peut-être autoriser l'application dans:")
        print("  Préférences Système > Sécurité et confidentialité")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Erreur lors de la construction: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("\n✗ Erreur: PyInstaller n'est pas installé.")
        print("Installez-le avec: pip install pyinstaller")
        sys.exit(1)


if __name__ == "__main__":
    build_mac()
