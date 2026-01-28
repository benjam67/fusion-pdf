#!/usr/bin/env python3
"""
Application GUI pour fusionner des PDFs.
Permet d'ajouter des PDFs, les réorganiser, et les fusionner dans l'ordre souhaité.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from merge_pdfs import merge_pdf_list


class PDFMergerGUI:
    def __init__(self, root):
        self.root = root
        
        self.root.title("Fusion de PDFs")
        self.root.geometry("800x650")
        self.root.minsize(750, 600)
        
        # Liste des PDFs à fusionner (ordre important)
        self.pdf_list = []
        
        # Dossier de sortie par défaut
        self.output_directory = Path.home() / "Desktop"
        
        # Variables pour le drag & drop interne
        self.drag_start_index = None
        self.drag_current_index = None
        self.separator_index = None  # Index du séparateur visuel
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        
        # Frame principal avec padding
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titre
        title_label = ttk.Label(main_frame, text="Fusion de PDFs", font=("Arial", 18, "bold"))
        title_label.pack(pady=(0, 15))
        
        # Section 1: Ajout de PDFs
        add_frame = ttk.LabelFrame(main_frame, text="Ajouter des PDFs", padding="10")
        add_frame.pack(fill=tk.X, pady=(0, 10))
        
        add_button = ttk.Button(add_frame, text="Ajouter des PDFs", command=self.add_pdfs)
        add_button.pack(fill=tk.X)
        
        # Section 2: Liste des PDFs avec réorganisation
        list_frame = ttk.LabelFrame(main_frame, text="PDFs à fusionner (glissez pour réorganiser)", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Frame interne pour la liste et les boutons (côte à côte)
        list_inner_frame = ttk.Frame(list_frame)
        list_inner_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame pour la liste avec scrollbar
        listbox_frame = ttk.Frame(list_inner_frame)
        listbox_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Scrollbar pour la liste
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Liste des PDFs
        self.pdf_listbox = tk.Listbox(listbox_frame, height=12, yscrollcommand=scrollbar.set,
                                       selectmode=tk.SINGLE, activestyle='dotbox',
                                       font=("Arial", 11))
        self.pdf_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.pdf_listbox.yview)
        
        # Configurer le drag & drop interne pour réorganiser
        self.pdf_listbox.bind('<Button-1>', self.on_listbox_click)
        self.pdf_listbox.bind('<B1-Motion>', self.on_listbox_drag)
        self.pdf_listbox.bind('<ButtonRelease-1>', self.on_listbox_drop)
        
        # Boutons de contrôle de la liste
        list_buttons_frame = ttk.Frame(list_inner_frame)
        list_buttons_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(list_buttons_frame, text="↑ Monter", command=self.move_up, width=14).pack(pady=3, fill=tk.X)
        ttk.Button(list_buttons_frame, text="↓ Descendre", command=self.move_down, width=14).pack(pady=3, fill=tk.X)
        ttk.Button(list_buttons_frame, text="Supprimer", command=self.remove_selected, width=14).pack(pady=3, fill=tk.X)
        ttk.Button(list_buttons_frame, text="Tout effacer", command=self.clear_all, width=14).pack(pady=3, fill=tk.X)
        
        # Section 3: Paramètres de sortie
        output_frame = ttk.LabelFrame(main_frame, text="Fichier de sortie", padding="10")
        output_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Ligne 1: Nom du fichier et bouton
        filename_row = ttk.Frame(output_frame)
        filename_row.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(filename_row, text="Nom du fichier:").pack(side=tk.LEFT, padx=(0, 10))
        self.filename_var = tk.StringVar(value="merged.pdf")
        filename_entry = ttk.Entry(filename_row, textvariable=self.filename_var, width=30)
        filename_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        ttk.Button(filename_row, text="Choisir l'emplacement", command=self.choose_output_directory).pack(side=tk.LEFT)
        
        # Ligne 2: Affichage du chemin complet
        self.output_path_label = ttk.Label(output_frame, text="", foreground="gray", wraplength=700)
        self.output_path_label.pack(anchor=tk.W)
        self.update_output_path_display()
        
        # Mettre à jour l'affichage quand le nom change
        self.filename_var.trace_add("write", lambda *args: self.update_output_path_display())
        
        # Section 4: Actions et progression
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(5, 10))
        
        # Barre de progression et bouton côte à côte
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(action_frame, variable=self.progress_var, maximum=100, length=400)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15))
        
        self.merge_button = ttk.Button(action_frame, text="Fusionner", command=self.merge_pdfs, state=tk.DISABLED)
        self.merge_button.pack(side=tk.RIGHT, ipadx=20, ipady=5)
        
        # Mettre à jour l'état du bouton selon la liste
        self.update_merge_button_state()
    
    # --- Drag & Drop interne pour réorganiser ---
    
    def on_listbox_click(self, event):
        """Début du drag dans la listbox."""
        index = self.pdf_listbox.nearest(event.y)
        if index >= 0 and index < len(self.pdf_list):
            self.drag_start_index = index
            self.drag_current_index = index
            self.pdf_listbox.selection_clear(0, tk.END)
            self.pdf_listbox.selection_set(index)
    
    def on_listbox_drag(self, event):
        """Pendant le drag dans la listbox."""
        if self.drag_start_index is None:
            return
        
        # Changer le curseur pour indiquer le drag
        self.pdf_listbox.config(cursor="closedhand")
        
        # Calculer l'index en tenant compte du séparateur éventuel
        nearest = self.pdf_listbox.nearest(event.y)
        
        # Ajuster l'index si on est après le séparateur
        current_index = nearest
        if self.separator_index is not None:
            if nearest > self.separator_index:
                current_index = nearest - 1
            elif nearest == self.separator_index:
                # On est sur le séparateur, garder l'index précédent
                current_index = self.drag_current_index
        
        # S'assurer que l'index est valide
        if current_index < 0:
            current_index = 0
        if current_index >= len(self.pdf_list):
            current_index = len(self.pdf_list) - 1
        
        # Mettre à jour seulement si l'index a changé
        if current_index != self.drag_current_index:
            self.drag_current_index = current_index
            self.update_drag_visual()
    
    def update_drag_visual(self):
        """Met à jour l'affichage visuel pendant le drag avec une ligne de séparation."""
        if self.drag_start_index is None:
            return
        
        # Supprimer l'ancien séparateur s'il existe
        self.remove_separator()
        
        # Reconstruire la liste avec le séparateur
        self.pdf_listbox.delete(0, tk.END)
        
        separator_line = "━" * 50  # Ligne épaisse Unicode
        
        for idx, pdf_path in enumerate(self.pdf_list):
            display_name = f"{idx + 1}. {pdf_path.name}"
            self.pdf_listbox.insert(tk.END, display_name)
            
            # Insérer le séparateur après l'élément cible (si différent de l'élément déplacé)
            if idx == self.drag_current_index and self.drag_current_index != self.drag_start_index:
                self.pdf_listbox.insert(tk.END, separator_line)
                self.separator_index = idx + 1
                # Colorer le séparateur
                self.pdf_listbox.itemconfig(self.separator_index, fg="#0066CC", selectbackground="#0066CC")
        
        # Garder la sélection sur l'élément qu'on déplace
        self.pdf_listbox.selection_clear(0, tk.END)
        # Ajuster l'index de sélection si le séparateur est avant
        select_idx = self.drag_start_index
        if self.separator_index is not None and self.separator_index <= self.drag_start_index:
            select_idx = self.drag_start_index + 1
        self.pdf_listbox.selection_set(select_idx)
    
    def remove_separator(self):
        """Supprime le séparateur visuel."""
        self.separator_index = None
    
    def on_listbox_drop(self, event):
        """Fin du drag dans la listbox - réorganiser."""
        if self.drag_start_index is None:
            return
        
        # Restaurer le curseur
        self.pdf_listbox.config(cursor="")
        
        # Supprimer le séparateur
        self.remove_separator()
        
        # Obtenir l'index de destination (celui qu'on avait pendant le drag)
        drop_index = self.drag_current_index
        
        # S'assurer que les indices sont valides
        if drop_index < 0:
            drop_index = 0
        if drop_index >= len(self.pdf_list):
            drop_index = len(self.pdf_list) - 1
        
        # Si on a bougé, réorganiser la liste
        if drop_index != self.drag_start_index and len(self.pdf_list) > 1:
            # Retirer l'élément de sa position originale
            item = self.pdf_list.pop(self.drag_start_index)
            # L'insérer à la nouvelle position
            self.pdf_list.insert(drop_index, item)
        
        # Toujours mettre à jour l'affichage pour supprimer le séparateur
        self.update_listbox()
        
        # Sélectionner l'élément déplacé
        if drop_index != self.drag_start_index and len(self.pdf_list) > 1:
            self.pdf_listbox.selection_set(drop_index)
            self.pdf_listbox.see(drop_index)
        
        self.drag_start_index = None
        self.drag_current_index = None
    
    def add_pdfs(self):
        """Ouvre une boîte de dialogue pour sélectionner des PDFs."""
        files = filedialog.askopenfilenames(
            title="Sélectionner des fichiers PDF",
            filetypes=[("Fichiers PDF", "*.pdf"), ("Tous les fichiers", "*.*")]
        )
        
        if files:
            for file_path in files:
                self.add_pdf_to_list(Path(file_path))
    
    def add_pdf_to_list(self, pdf_path, show_error=True):
        """Ajoute un PDF à la liste s'il n'est pas déjà présent."""
        pdf_path = Path(pdf_path).resolve()
        
        if not pdf_path.exists():
            if show_error:
                messagebox.showerror("Erreur", f"Le fichier n'existe pas: {pdf_path}")
            return False
        
        if pdf_path.suffix.lower() != '.pdf':
            if show_error:
                messagebox.showerror("Erreur", f"Le fichier n'est pas un PDF: {pdf_path}")
            return False
        
        # Vérifier si déjà présent
        if pdf_path in self.pdf_list:
            return False
        
        self.pdf_list.append(pdf_path)
        self.update_listbox()
        self.update_merge_button_state()
        return True
    
    def update_listbox(self):
        """Met à jour l'affichage de la liste."""
        self.pdf_listbox.delete(0, tk.END)
        for idx, pdf_path in enumerate(self.pdf_list, 1):
            display_name = f"{idx}. {pdf_path.name}"
            self.pdf_listbox.insert(tk.END, display_name)
    
    def move_up(self):
        """Déplace l'élément sélectionné vers le haut."""
        selection = self.pdf_listbox.curselection()
        if selection and selection[0] > 0:
            idx = selection[0]
            self.pdf_list[idx], self.pdf_list[idx - 1] = self.pdf_list[idx - 1], self.pdf_list[idx]
            self.update_listbox()
            self.pdf_listbox.selection_set(idx - 1)
            self.pdf_listbox.see(idx - 1)
    
    def move_down(self):
        """Déplace l'élément sélectionné vers le bas."""
        selection = self.pdf_listbox.curselection()
        if selection and selection[0] < len(self.pdf_list) - 1:
            idx = selection[0]
            self.pdf_list[idx], self.pdf_list[idx + 1] = self.pdf_list[idx + 1], self.pdf_list[idx]
            self.update_listbox()
            self.pdf_listbox.selection_set(idx + 1)
            self.pdf_listbox.see(idx + 1)
    
    def remove_selected(self):
        """Supprime l'élément sélectionné de la liste."""
        selection = self.pdf_listbox.curselection()
        if selection:
            idx = selection[0]
            self.pdf_list.pop(idx)
            self.update_listbox()
            self.update_merge_button_state()
    
    def clear_all(self):
        """Efface toute la liste."""
        if self.pdf_list:
            if messagebox.askyesno("Confirmation", "Voulez-vous vraiment effacer toute la liste ?"):
                self.pdf_list.clear()
                self.update_listbox()
                self.update_merge_button_state()
    
    def choose_output_directory(self):
        """Ouvre une boîte de dialogue pour choisir le dossier de sortie."""
        directory = filedialog.askdirectory(
            title="Choisir le dossier de sauvegarde",
            initialdir=str(self.output_directory)
        )
        
        if directory:
            self.output_directory = Path(directory)
            self.update_output_path_display()
    
    def update_output_path_display(self):
        """Met à jour l'affichage du chemin de sortie."""
        filename = self.filename_var.get().strip()
        if not filename:
            filename = "merged.pdf"
        
        # Ajouter .pdf si absent
        if not filename.lower().endswith('.pdf'):
            filename += '.pdf'
        
        output_path = self.output_directory / filename
        self.output_path_label.config(text=f"Sera sauvegardé dans: {output_path}")
    
    def validate_filename(self):
        """Valide le nom de fichier."""
        filename = self.filename_var.get().strip()
        
        if not filename:
            return False
        
        # Nettoyer le nom de fichier (enlever les caractères interdits)
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # Ajouter .pdf si absent
        if not filename.lower().endswith('.pdf'):
            filename += '.pdf'
        
        self.filename_var.set(filename)
        return True
    
    def update_merge_button_state(self):
        """Met à jour l'état du bouton Fusionner."""
        if len(self.pdf_list) > 0:
            self.merge_button.config(state=tk.NORMAL)
        else:
            self.merge_button.config(state=tk.DISABLED)
    
    def get_unique_output_path(self, output_path):
        """
        Retourne un chemin unique en ajoutant (1), (2), etc. si le fichier existe déjà.
        """
        if not output_path.exists():
            return output_path
        
        # Séparer le nom de base et l'extension
        base_name = output_path.stem
        extension = output_path.suffix
        directory = output_path.parent
        
        # Chercher un numéro disponible
        counter = 1
        while True:
            new_name = f"{base_name}({counter}){extension}"
            new_path = directory / new_name
            if not new_path.exists():
                return new_path
            counter += 1
    
    def merge_pdfs(self):
        """Lance la fusion des PDFs."""
        if not self.pdf_list:
            messagebox.showwarning("Attention", "Aucun PDF à fusionner.")
            return
        
        if not self.validate_filename():
            messagebox.showerror("Erreur", "Nom de fichier invalide.")
            return
        
        # Préparer le chemin de sortie
        filename = self.filename_var.get().strip()
        if not filename.lower().endswith('.pdf'):
            filename += '.pdf'
        
        output_path = self.output_directory / filename
        
        # Si le fichier existe déjà, trouver un nom unique avec (1), (2), etc.
        output_path = self.get_unique_output_path(output_path)
        
        # Désactiver le bouton pendant la fusion
        self.merge_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        
        try:
            # Callback de progression
            def progress_callback(current, total, filename):
                progress = (current / total) * 100
                self.progress_var.set(progress)
                self.root.update()
            
            # Lancer la fusion
            merge_pdf_list(self.pdf_list, output_path, progress_callback)
            
            self.progress_var.set(100)
            messagebox.showinfo("Succès", f"Les PDFs ont été fusionnés avec succès!\n\nFichier créé:\n{output_path}")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur s'est produite lors de la fusion:\n\n{e}")
        
        finally:
            self.merge_button.config(state=tk.NORMAL)
            self.progress_var.set(0)


def main():
    """Fonction principale."""
    root = tk.Tk()
    app = PDFMergerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
