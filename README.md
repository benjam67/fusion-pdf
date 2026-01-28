# Fusion de PDFs - Application GUI

Application graphique autonome pour fusionner plusieurs fichiers PDF dans un ordre personnalisé.

## Fonctionnalités

- ✅ Ajout de PDFs par sélection de fichiers ou glisser-déposer
- ✅ Réorganisation de l'ordre des PDFs (drag-and-drop ou boutons)
- ✅ Choix du nom et de l'emplacement du fichier de sortie
- ✅ Barre de progression pendant la fusion
- ✅ Interface simple et intuitive
- ✅ Exécutable autonome (pas besoin de Python installé)

## Installation pour développement

1. Installer les dépendances :
```bash
pip install -r requirements.txt
```

2. Lancer l'application :
```bash
python merge_pdfs_gui.py
```

## Création des exécutables

### Prérequis

- Python 3.8 ou supérieur
- PyInstaller installé (via `pip install pyinstaller`)

### Windows

Pour créer l'exécutable Windows (`.exe`) :

```bash
python build_windows.py
```

Ou manuellement :
```bash
pyinstaller --onefile --windowed --name=MergePDF --clean merge_pdfs_gui.py
```

L'exécutable se trouve dans le dossier `dist/MergePDF.exe`.

### Mac

Pour créer l'application Mac (`.app`) :

```bash
python build_mac.py
```

Ou manuellement :
```bash
pyinstaller --onefile --windowed --name=MergePDF --clean merge_pdfs_gui.py
```

L'application se trouve dans le dossier `dist/MergePDF.app`.

**Note Mac** : La première fois que vous ouvrez l'application, macOS peut bloquer l'exécution. Pour l'autoriser :
1. Aller dans **Préférences Système** > **Sécurité et confidentialité**
2. Cliquer sur **Ouvrir quand même** à côté du message d'avertissement

## Utilisation

### Pour l'utilisateur final

1. **Lancer l'application** : Double-cliquer sur `MergePDF.exe` (Windows) ou `MergePDF.app` (Mac)

2. **Ajouter des PDFs** :
   - Cliquer sur "Ajouter des PDFs" pour sélectionner des fichiers
   - Ou glisser-déposer des fichiers PDF directement dans la liste

3. **Réorganiser l'ordre** :
   - Utiliser les boutons "↑ Monter" et "↓ Descendre"
   - Ou glisser-déposer les éléments dans la liste pour les réorganiser
   - Utiliser "Supprimer" pour retirer un PDF de la liste

4. **Choisir le nom et l'emplacement** :
   - Saisir le nom du fichier de sortie dans le champ "Nom du fichier"
   - Cliquer sur "Choisir l'emplacement" pour sélectionner le dossier de sauvegarde

5. **Fusionner** :
   - Cliquer sur le bouton "Fusionner"
   - Attendre la fin du processus (barre de progression)
   - Le fichier fusionné sera créé à l'emplacement choisi

## Structure du projet

```
merge-pdf/
├── merge_pdfs.py          # Logique de fusion (réutilisable)
├── merge_pdfs_gui.py      # Interface graphique principale
├── build_windows.py       # Script de build pour Windows
├── build_mac.py           # Script de build pour Mac
├── requirements.txt       # Dépendances Python
└── README.md              # Ce fichier
```

## Distribution

Pour distribuer l'application à un collègue :

1. **Créer l'exécutable** selon la plateforme (Windows ou Mac)
2. **Tester l'exécutable** sur une machine sans Python installé
3. **Distribuer uniquement le fichier** :
   - Windows : `dist/MergePDF.exe`
   - Mac : `dist/MergePDF.app` (ou créer un .dmg pour faciliter la distribution)

L'utilisateur final n'a besoin que du fichier exécutable, aucune installation supplémentaire n'est requise.

## Dépannage

### L'application ne démarre pas

- **Windows** : Vérifier que Windows Defender ou l'antivirus ne bloque pas l'exécutable
- **Mac** : Autoriser l'application dans Préférences Système > Sécurité et confidentialité

### Erreur lors de la fusion

- Vérifier que tous les fichiers PDF sont valides et non corrompus
- Vérifier qu'il y a assez d'espace disque à l'emplacement de sauvegarde
- Vérifier les permissions d'écriture dans le dossier de sortie

### Le drag-and-drop ne fonctionne pas

- Sur certaines versions de macOS, le drag-and-drop peut nécessiter des permissions supplémentaires
- Utiliser les boutons "Ajouter des PDFs" et "Monter/Descendre" comme alternative

## Dépendances

- `pypdf>=3.0.0` : Bibliothèque pour manipuler les PDFs
- `pyinstaller>=6.0.0` : Pour créer les exécutables
- `tkinterdnd2>=0.3.0` : Support du drag-and-drop dans Tkinter

## Licence

Ce projet est fourni tel quel, sans garantie.
