"""
Interface de gestion des comptes bancaires.

Ce module contient l'interface graphique pour la gestion
des comptes du système bancaire.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from decimal import Decimal

from ..controllers.compte_controller import CompteController
from ..controllers.client_controller import ClientController
from ..utils.validators import ValidationError, valider_montant


class CompteView:
    """
    Vue pour la gestion des comptes bancaires.
    """
    
    def __init__(self, parent_frame, compte_controller: CompteController, 
                 client_controller: ClientController):
        """
        Initialise la vue comptes.
        
        Args:
            parent_frame: Frame parent
            compte_controller: Contrôleur des comptes
            client_controller: Contrôleur des clients
        """
        self.parent_frame = parent_frame
        self.compte_controller = compte_controller
        self.client_controller = client_controller
        
        self.setup_ui()
        self.refresh_compte_list()
    
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        # Titre
        title_label = ttk.Label(
            self.parent_frame,
            text="💳 Gestion des Comptes",
            font=('Helvetica', 18, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Frame principal
        main_frame = ttk.Frame(self.parent_frame)
        main_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Frame de gauche - Liste des comptes
        self.setup_compte_list(main_frame)
        
        # Frame de droite - Formulaire
        self.setup_compte_form(main_frame)
    
    def setup_compte_list(self, parent):
        """Configure la liste des comptes."""
        list_frame = ttk.LabelFrame(parent, text="📋 Liste des Comptes", padding="10")
        list_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(1, weight=1)
        
        # Barre de recherche
        search_frame = ttk.Frame(list_frame)
        search_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        search_frame.columnconfigure(1, weight=1)
        
        ttk.Label(search_frame, text="🔍").grid(row=0, column=0, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_changed)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Treeview pour la liste des comptes
        columns = ('Code', 'Client', 'Solde', 'État', 'Date')
        self.compte_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Configuration des colonnes
        self.compte_tree.heading('Code', text='Code Compte')
        self.compte_tree.heading('Client', text='Client')
        self.compte_tree.heading('Solde', text='Solde (DT)')
        self.compte_tree.heading('État', text='État')
        self.compte_tree.heading('Date', text='Ouverture')
        
        self.compte_tree.column('Code', width=100, minwidth=80)
        self.compte_tree.column('Client', width=150, minwidth=120)
        self.compte_tree.column('Solde', width=100, minwidth=80)
        self.compte_tree.column('État', width=80, minwidth=60)
        self.compte_tree.column('Date', width=120, minwidth=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.compte_tree.yview)
        self.compte_tree.configure(yscrollcommand=scrollbar.set)
        
        self.compte_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Événements
        self.compte_tree.bind('<<TreeviewSelect>>', self.on_compte_selected)
        
        # Boutons d'action
        button_frame = ttk.Frame(list_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="➕ Nouveau", command=self.show_add_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="❌ Fermer", command=self.fermer_compte).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🔄 Actualiser", command=self.refresh_compte_list).pack(side=tk.LEFT)
    
    def setup_compte_form(self, parent):
        """Configure le formulaire compte."""
        self.form_frame = ttk.LabelFrame(parent, text="📝 Informations Compte", padding="10")
        self.form_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # Variables du formulaire
        self.form_vars = {
            'code_cpt': tk.StringVar(),
            'code_cli': tk.StringVar(),
            'nom_client': tk.StringVar(),
            'solde_initial': tk.StringVar(),
            'solde_actuel': tk.StringVar(),
            'date_ouverture': tk.StringVar(),
            'statut': tk.StringVar()
        }
        
        # Mode du formulaire
        self.form_mode = tk.StringVar(value='view')
        
        # Création des champs
        row = 0
        
        # Code compte
        ttk.Label(self.form_frame, text="Code Compte:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.code_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['code_cpt'], state='readonly')
        self.code_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Client
        ttk.Label(self.form_frame, text="Client *:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.client_combo = ttk.Combobox(self.form_frame, textvariable=self.form_vars['nom_client'], state='readonly')
        self.client_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Solde initial (pour création)
        ttk.Label(self.form_frame, text="Solde Initial (DT) *:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.solde_initial_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['solde_initial'])
        self.solde_initial_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Solde actuel (lecture seule)
        ttk.Label(self.form_frame, text="Solde Actuel (DT):").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.solde_actuel_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['solde_actuel'], state='readonly')
        self.solde_actuel_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Date d'ouverture
        ttk.Label(self.form_frame, text="Date d'ouverture:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.date_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['date_ouverture'], state='readonly')
        self.date_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Statut
        ttk.Label(self.form_frame, text="Statut:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.statut_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['statut'], state='readonly')
        self.statut_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Note sur les règles
        note_frame = ttk.Frame(self.form_frame)
        note_frame.grid(row=row, column=0, columnspan=2, pady=(10, 0))
        
        note_text = "📋 Règles:\n• Solde minimum: 250 DT\n• Un client peut avoir plusieurs comptes"
        ttk.Label(note_frame, text=note_text, font=('Arial', 9), foreground='blue').pack()
        row += 1
        
        # Boutons du formulaire
        self.button_frame = ttk.Frame(self.form_frame)
        self.button_frame.grid(row=row, column=0, columnspan=2, pady=(20, 0))
        
        self.save_button = ttk.Button(self.button_frame, text="💾 Créer Compte", command=self.save_compte)
        self.cancel_button = ttk.Button(self.button_frame, text="❌ Annuler", command=self.cancel_form)
        
        # Configuration du redimensionnement
        self.form_frame.columnconfigure(1, weight=1)
        
        # Charger les clients dans la combobox
        self.load_clients()
        
        # Initialiser en mode visualisation
        self.set_form_mode('view')
    
    def load_clients(self):
        """Charge la liste des clients dans la combobox."""
        try:
            clients = self.client_controller.lister_clients()
            client_list = []
            self.client_dict = {}
            
            for client in clients:
                nom_complet = f"{client.nom_complet()} (ID: {client.code_cli})"
                client_list.append(nom_complet)
                self.client_dict[nom_complet] = client.code_cli
            
            self.client_combo['values'] = client_list
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement des clients: {e}")
    
    def set_form_mode(self, mode: str):
        """Change le mode du formulaire."""
        self.form_mode.set(mode)
        
        if mode == 'view':
            self.client_combo.config(state='disabled')
            self.solde_initial_entry.config(state='readonly')
            self.save_button.pack_forget()
            self.cancel_button.pack_forget()
        else:  # mode 'add'
            self.client_combo.config(state='readonly')
            self.solde_initial_entry.config(state='normal')
            self.save_button.pack(side=tk.LEFT, padx=(0, 5))
            self.cancel_button.pack(side=tk.LEFT)
            
            # Générer nouveau code compte
            nouveau_code = self.compte_controller.generer_code_compte_suivant()
            self.form_vars['code_cpt'].set(str(nouveau_code))
    
    def clear_form(self):
        """Vide le formulaire."""
        for var in self.form_vars.values():
            var.set('')
    
    def load_compte_data(self, compte):
        """Charge les données d'un compte dans le formulaire."""
        self.form_vars['code_cpt'].set(str(compte.code_cpt))
        self.form_vars['code_cli'].set(str(compte.code_cli))
        self.form_vars['solde_actuel'].set(f"{compte.solde:.3f}")
        self.form_vars['date_ouverture'].set(compte.d_cpt.strftime("%d/%m/%Y %H:%M"))
        self.form_vars['statut'].set("Actif" if compte.actif else "Fermé")
        
        # Charger le nom du client
        client = self.client_controller.obtenir_client(compte.code_cli)
        if client:
            self.form_vars['nom_client'].set(client.nom_complet())
    
    def refresh_compte_list(self):
        """Actualise la liste des comptes."""
        for item in self.compte_tree.get_children():
            self.compte_tree.delete(item)
        
        comptes_avec_clients = self.compte_controller.rechercher_comptes("")
        
        for compte, nom_client in comptes_avec_clients:
            statut = "Actif" if compte.actif else "Fermé"
            date_str = compte.d_cpt.strftime("%d/%m/%Y")
            
            self.compte_tree.insert('', tk.END, values=(
                compte.code_cpt,
                nom_client,
                f"{compte.solde:.3f}",
                statut,
                date_str
            ))
    
    def on_search_changed(self, *args):
        """Gère la recherche en temps réel."""
        search_term = self.search_var.get()
        
        for item in self.compte_tree.get_children():
            self.compte_tree.delete(item)
        
        comptes_avec_clients = self.compte_controller.rechercher_comptes(search_term)
        
        for compte, nom_client in comptes_avec_clients:
            statut = "Actif" if compte.actif else "Fermé"
            date_str = compte.d_cpt.strftime("%d/%m/%Y")
            
            self.compte_tree.insert('', tk.END, values=(
                compte.code_cpt,
                nom_client,
                f"{compte.solde:.3f}",
                statut,
                date_str
            ))
    
    def on_compte_selected(self, event):
        """Gère la sélection d'un compte."""
        selection = self.compte_tree.selection()
        if not selection:
            self.clear_form()
            return
        
        item = self.compte_tree.item(selection[0])
        code_cpt = int(item['values'][0])
        
        compte = self.compte_controller.obtenir_compte(code_cpt)
        if compte:
            self.load_compte_data(compte)
            self.set_form_mode('view')
    
    def show_add_form(self):
        """Affiche le formulaire d'ajout."""
        if not self.client_combo['values']:
            messagebox.showwarning("Aucun Client", 
                                 "Aucun client disponible. Veuillez d'abord créer des clients.")
            return
        
        self.clear_form()
        self.set_form_mode('add')
        self.client_combo.focus()
    
    def save_compte(self):
        """Sauvegarde le compte."""
        try:
            code_cpt = int(self.form_vars['code_cpt'].get())
            nom_client_selectionne = self.form_vars['nom_client'].get()
            solde_initial_str = self.form_vars['solde_initial'].get()
            
            if not nom_client_selectionne:
                messagebox.showerror("Erreur", "Veuillez sélectionner un client")
                return
            
            if not solde_initial_str:
                messagebox.showerror("Erreur", "Veuillez saisir le solde initial")
                return
            
            code_cli = self.client_dict[nom_client_selectionne]
            solde_initial = valider_montant(solde_initial_str)
            
            success, message = self.compte_controller.creer_compte(code_cpt, code_cli, solde_initial)
            
            if success:
                messagebox.showinfo("Succès", message)
                self.refresh_compte_list()
                self.set_form_mode('view')
                
                # Resélectionner le compte créé
                for item in self.compte_tree.get_children():
                    if self.compte_tree.item(item)['values'][0] == code_cpt:
                        self.compte_tree.selection_set(item)
                        break
            else:
                messagebox.showerror("Erreur", message)
                
        except ValueError as e:
            messagebox.showerror("Erreur", f"Montant invalide: {e}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")
    
    def cancel_form(self):
        """Annule l'édition du formulaire."""
        self.set_form_mode('view')
        selection = self.compte_tree.selection()
        if selection:
            self.on_compte_selected(None)
        else:
            self.clear_form()
    
    def fermer_compte(self):
        """Ferme le compte sélectionné."""
        selection = self.compte_tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un compte à fermer")
            return
        
        item = self.compte_tree.item(selection[0])
        code_cpt = int(item['values'][0])
        nom_client = item['values'][1]
        
        # Vérifier si le compte est déjà fermé
        if item['values'][3] == "Fermé":
            messagebox.showinfo("Information", "Ce compte est déjà fermé")
            return
        
        # Confirmation
        if not messagebox.askyesno("Confirmation", 
                                  f"Êtes-vous sûr de vouloir fermer le compte {code_cpt} de {nom_client} ?"):
            return
        
        success, message = self.compte_controller.fermer_compte(code_cpt)
        
        if success:
            messagebox.showinfo("Succès", message)
            self.refresh_compte_list()
            self.clear_form()
            self.set_form_mode('view')
        else:
            messagebox.showerror("Erreur", message)