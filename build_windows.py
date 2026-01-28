#!/usr/bin/env python3
"""
Script pour créer l'exécutable Windows (.exe) avec PyInstaller.
"""

import subprocess
import sys
from pathlib import Path

def build_windows():
    """Crée l'exécutable Windows."""
    script_dir = Path(__file__).parent
    gui_script = script_dir / "merge_pdfs_gui.py"
    
    if not gui_script.exists():
        print(f"Erreur: {gui_script} introuvable.")
        sys.exit(1)
    
    print("Construction de l'exécutable Windows...")
    print("=" * 50)
    
    # Commande PyInstaller pour Windows
    cmd = [
        "pyinstaller",
        "--onefile",              # Un seul fichier exécutable
        "--windowed",             # Pas de console (mode GUI)
        "--name=MergePDF",        # Nom de l'exécutable
        "--clean",                # Nettoyer le cache avant de construire
        str(gui_script)
    ]
    
    # Options supplémentaires optionnelles
    # --icon=icon.ico              # Ajouter une icône personnalisée
    # --add-data="data;data"       # Ajouter des données supplémentaires
    
    try:
        subprocess.run(cmd, check=True)
        print("\n" + "=" * 50)
        print("✓ Construction terminée avec succès!")
        print(f"L'exécutable se trouve dans: {script_dir / 'dist' / 'MergePDF.exe'}")
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Erreur lors de la construction: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("\n✗ Erreur: PyInstaller n'est pas installé.")
        print("Installez-le avec: pip install pyinstaller")
        sys.exit(1)


if __name__ == "__main__":
    build_windows()
