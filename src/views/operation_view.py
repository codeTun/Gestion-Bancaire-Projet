"""
Interface de gestion des opérations bancaires.

Ce module contient l'interface graphique pour effectuer
les opérations de retrait et versement.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from decimal import Decimal
from datetime import datetime

from ..controllers.operation_controller import OperationController
from ..controllers.compte_controller import CompteController
from ..controllers.client_controller import ClientController
from ..utils.validators import ValidationError, valider_montant


class OperationView:
    """
    Vue pour la gestion des opérations bancaires.
    """
    
    def __init__(self, parent_frame, operation_controller: OperationController,
                 compte_controller: CompteController, client_controller: ClientController):
        """
        Initialise la vue opérations.
        
        Args:
            parent_frame: Frame parent
            operation_controller: Contrôleur des opérations
            compte_controller: Contrôleur des comptes
            client_controller: Contrôleur des clients
        """
        self.parent_frame = parent_frame
        self.operation_controller = operation_controller
        self.compte_controller = compte_controller
        self.client_controller = client_controller
        
        self.setup_ui()
        self.load_comptes()
        self.refresh_recent_operations()
    
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        # Titre
        title_label = ttk.Label(
            self.parent_frame,
            text="💰 Opérations Bancaires",
            font=('Helvetica', 18, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Notebook pour les onglets
        self.notebook = ttk.Notebook(self.parent_frame)
        self.notebook.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Onglet Opérations
        self.operation_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.operation_frame, text="💸 Effectuer une Opération")
        
        # Onglet Historique
        self.historique_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.historique_frame, text="📋 Historique")
        
        # Configuration des onglets
        self.setup_operation_tab()
        self.setup_historique_tab()
    
    def setup_operation_tab(self):
        """Configure l'onglet des opérations."""
        # Frame principal
        main_frame = ttk.Frame(self.operation_frame, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Frame de gauche - Sélection du compte
        self.setup_compte_selection(main_frame)
        
        # Frame de droite - Opérations
        self.setup_operation_forms(main_frame)
    
    def setup_compte_selection(self, parent):
        """Configure la sélection du compte."""
        compte_frame = ttk.LabelFrame(parent, text="🔍 Sélection du Compte", padding="10")
        compte_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        compte_frame.columnconfigure(1, weight=1)
        
        # Recherche de compte
        ttk.Label(compte_frame, text="Code Compte:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.compte_search_var = tk.StringVar()
        self.compte_search_var.trace('w', self.on_compte_search)
        compte_entry = ttk.Entry(compte_frame, textvariable=self.compte_search_var)
        compte_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        
        # Ou sélection dans la liste
        ttk.Label(compte_frame, text="Ou sélectionner:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.compte_combo = ttk.Combobox(compte_frame, state='readonly')
        self.compte_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.compte_combo.bind('<<ComboboxSelected>>', self.on_compte_selected)
        
        # Informations du compte sélectionné
        info_frame = ttk.LabelFrame(compte_frame, text="📊 Informations du Compte")
        info_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(20, 0))
        info_frame.columnconfigure(1, weight=1)
        
        self.compte_info_vars = {
            'code_cpt': tk.StringVar(),
            'client': tk.StringVar(),
            'solde': tk.StringVar(),
            'statut': tk.StringVar()
        }
        
        row = 0
        for label, var in self.compte_info_vars.items():
            ttk.Label(info_frame, text=f"{label.replace('_', ' ').title()}:").grid(
                row=row, column=0, sticky=tk.W, pady=2, padx=5)
            ttk.Label(info_frame, textvariable=var, font=('Arial', 9, 'bold')).grid(
                row=row, column=1, sticky=tk.W, pady=2, padx=(10, 5))
            row += 1
    
    def setup_operation_forms(self, parent):
        """Configure les formulaires d'opérations."""
        operation_frame = ttk.LabelFrame(parent, text="💳 Effectuer une Opération", padding="10")
        operation_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # Variables d'opération
        self.operation_vars = {
            'type': tk.StringVar(value='versement'),
            'montant': tk.StringVar(),
            'description': tk.StringVar()
        }
        
        # Type d'opération
        ttk.Label(operation_frame, text="Type d'opération:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        type_frame = ttk.Frame(operation_frame)
        type_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        
        ttk.Radiobutton(type_frame, text="💵 Versement", 
                       variable=self.operation_vars['type'], value='versement').pack(side=tk.LEFT)
        ttk.Radiobutton(type_frame, text="💸 Retrait", 
                       variable=self.operation_vars['type'], value='retrait').pack(side=tk.LEFT, padx=(20, 0))
        
        # Montant
        ttk.Label(operation_frame, text="Montant (DT):").grid(row=1, column=0, sticky=tk.W, pady=5)
        montant_entry = ttk.Entry(operation_frame, textvariable=self.operation_vars['montant'])
        montant_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        
        # Description
        ttk.Label(operation_frame, text="Description:").grid(row=2, column=0, sticky=tk.W, pady=5)
        description_entry = ttk.Entry(operation_frame, textvariable=self.operation_vars['description'])
        description_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        
        # Règles et limites
        rules_frame = ttk.Frame(operation_frame)
        rules_frame.grid(row=3, column=0, columnspan=2, pady=(20, 10))
        
        rules_text = """📋 Règles:
• Retrait maximum: 500 DT par opération
• Versement: Montant libre (positif)
• Vérification automatique du solde"""
        
        ttk.Label(rules_frame, text=rules_text, font=('Arial', 9), 
                 foreground='blue', justify=tk.LEFT).pack()
        
        # Bouton d'exécution
        execute_button = ttk.Button(operation_frame, text="✅ Exécuter l'Opération", 
                                  command=self.execute_operation)
        execute_button.grid(row=4, column=0, columnspan=2, pady=(20, 0))
        
        # Configuration du redimensionnement
        operation_frame.columnconfigure(1, weight=1)
    
    def setup_historique_tab(self):
        """Configure l'onglet historique."""
        hist_frame = ttk.Frame(self.historique_frame, padding="10")
        hist_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        hist_frame.columnconfigure(0, weight=1)
        hist_frame.rowconfigure(1, weight=1)
        
        # Contrôles de filtre
        filter_frame = ttk.LabelFrame(hist_frame, text="🔍 Filtres", padding="5")
        filter_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(filter_frame, text="Compte:").grid(row=0, column=0, padx=5)
        
        self.hist_compte_combo = ttk.Combobox(filter_frame, state='readonly')
        self.hist_compte_combo.grid(row=0, column=1, padx=5)
        self.hist_compte_combo.bind('<<ComboboxSelected>>', self.on_hist_compte_selected)
        
        ttk.Button(filter_frame, text="🔄 Actualiser", 
                  command=self.refresh_recent_operations).grid(row=0, column=2, padx=10)
        
        # Liste des opérations récentes
        operations_frame = ttk.LabelFrame(hist_frame, text="📋 Opérations Récentes")
        operations_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        operations_frame.columnconfigure(0, weight=1)
        operations_frame.rowconfigure(0, weight=1)
        
        # Treeview pour l'historique
        columns = ('Date', 'Compte', 'Client', 'Type', 'Montant', 'Solde', 'Description')
        self.hist_tree = ttk.Treeview(operations_frame, columns=columns, show='headings', height=20)
        
        # Configuration des colonnes
        self.hist_tree.heading('Date', text='Date/Heure')
        self.hist_tree.heading('Compte', text='Compte')
        self.hist_tree.heading('Client', text='Client')
        self.hist_tree.heading('Type', text='Type')
        self.hist_tree.heading('Montant', text='Montant (DT)')
        self.hist_tree.heading('Solde', text='Solde Après (DT)')
        self.hist_tree.heading('Description', text='Description')
        
        self.hist_tree.column('Date', width=120)
        self.hist_tree.column('Compte', width=80)
        self.hist_tree.column('Client', width=120)
        self.hist_tree.column('Type', width=80)
        self.hist_tree.column('Montant', width=100)
        self.hist_tree.column('Solde', width=120)
        self.hist_tree.column('Description', width=150)
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(operations_frame, orient=tk.VERTICAL, command=self.hist_tree.yview)
        h_scroll = ttk.Scrollbar(operations_frame, orient=tk.HORIZONTAL, command=self.hist_tree.xview)
        self.hist_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.hist_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scroll.grid(row=1, column=0, sticky=(tk.W, tk.E))
    
    def load_comptes(self):
        """Charge la liste des comptes actifs."""
        try:
            comptes = self.compte_controller.lister_comptes_actifs()
            compte_list = []
            self.compte_dict = {}
            
            for compte in comptes:
                client = self.client_controller.obtenir_client(compte.code_cli)
                nom_client = client.nom_complet() if client else "Client inconnu"
                
                compte_str = f"{compte.code_cpt} - {nom_client} ({compte.solde:.3f} DT)"
                compte_list.append(compte_str)
                self.compte_dict[compte_str] = compte.code_cpt
            
            self.compte_combo['values'] = compte_list
            self.hist_compte_combo['values'] = ["Tous les comptes"] + compte_list
            self.hist_compte_combo.set("Tous les comptes")
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement des comptes: {e}")
    
    def on_compte_search(self, *args):
        """Gère la recherche de compte par code."""
        code_str = self.compte_search_var.get().strip()
        if not code_str:
            self.clear_compte_info()
            return
        
        try:
            code_cpt = int(code_str)
            compte = self.compte_controller.obtenir_compte(code_cpt)
            
            if compte:
                self.load_compte_info(compte)
            else:
                self.clear_compte_info()
                
        except ValueError:
            self.clear_compte_info()
    
    def on_compte_selected(self, event):
        """Gère la sélection dans la combobox."""
        selection = self.compte_combo.get()
        if selection and selection in self.compte_dict:
            code_cpt = self.compte_dict[selection]
            compte = self.compte_controller.obtenir_compte(code_cpt)
            if compte:
                self.load_compte_info(compte)
                self.compte_search_var.set(str(code_cpt))
    
    def load_compte_info(self, compte):
        """Charge les informations d'un compte."""
        client = self.client_controller.obtenir_client(compte.code_cli)
        
        self.compte_info_vars['code_cpt'].set(str(compte.code_cpt))
        self.compte_info_vars['client'].set(client.nom_complet() if client else "Client inconnu")
        self.compte_info_vars['solde'].set(f"{compte.solde:.3f} DT")
        self.compte_info_vars['statut'].set("Actif" if compte.actif else "Fermé")
    
    def clear_compte_info(self):
        """Efface les informations du compte."""
        for var in self.compte_info_vars.values():
            var.set("")
    
    def execute_operation(self):
        """Exécute l'opération sélectionnée."""
        try:
            # Vérifier qu'un compte est sélectionné
            code_cpt_str = self.compte_info_vars['code_cpt'].get()
            if not code_cpt_str:
                messagebox.showwarning("Sélection", "Veuillez sélectionner un compte")
                return
            
            code_cpt = int(code_cpt_str)
            type_operation = self.operation_vars['type'].get()
            montant_str = self.operation_vars['montant'].get().strip()
            description = self.operation_vars['description'].get().strip()
            
            if not montant_str:
                messagebox.showerror("Erreur", "Veuillez saisir un montant")
                return
            
            montant = valider_montant(montant_str)
            
            if not description:
                description = "Versement" if type_operation == 'versement' else "Retrait"
            
            # Exécuter l'opération
            if type_operation == 'versement':
                success, message, nouveau_solde = self.compte_controller.effectuer_versement(
                    code_cpt, montant, description)
            else:  # retrait
                success, message, nouveau_solde = self.compte_controller.effectuer_retrait(
                    code_cpt, montant, description)
            
            if success:
                messagebox.showinfo("Succès", message)
                
                # Mettre à jour l'affichage
                if nouveau_solde is not None:
                    self.compte_info_vars['solde'].set(f"{nouveau_solde:.3f} DT")
                
                # Recharger les données
                self.load_comptes()
                self.refresh_recent_operations()
                
                # Vider le formulaire
                self.operation_vars['montant'].set("")
                self.operation_vars['description'].set("")
                
            else:
                messagebox.showerror("Erreur", message)
                
        except ValueError as e:
            messagebox.showerror("Erreur", f"Montant invalide: {e}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")
    
    def on_hist_compte_selected(self, event):
        """Gère la sélection de compte pour l'historique."""
        self.refresh_operations_for_compte()
    
    def refresh_recent_operations(self):
        """Actualise la liste des opérations récentes."""
        try:
            # Vider la liste actuelle
            for item in self.hist_tree.get_children():
                self.hist_tree.delete(item)
            
            # Récupérer les opérations récentes
            operations = self.operation_controller.obtenir_operations_recentes(50)
            
            for operation in operations:
                date_str = operation['date'].strftime("%d/%m/%Y %H:%M")
                montant_str = f"{operation['montant']:+.3f}"
                
                self.hist_tree.insert('', tk.END, values=(
                    date_str,
                    operation['code_cpt'],
                    operation['nom_client'],
                    operation['type'],
                    montant_str,
                    f"{operation['solde_apres']:.3f}",
                    operation['description']
                ))
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement de l'historique: {e}")
    
    def refresh_operations_for_compte(self):
        """Actualise les opérations pour un compte spécifique."""
        try:
            selection = self.hist_compte_combo.get()
            
            # Vider la liste actuelle
            for item in self.hist_tree.get_children():
                self.hist_tree.delete(item)
            
            if selection == "Tous les comptes" or not selection:
                self.refresh_recent_operations()
                return
            
            if selection not in self.compte_dict:
                return
            
            code_cpt = self.compte_dict[selection]
            operations = self.operation_controller.obtenir_historique_operations(code_cpt, limite=50)
            
            for operation in operations:
                date_str = operation['date'].strftime("%d/%m/%Y %H:%M")
                montant_str = f"{operation['montant']:+.3f}"
                
                # Obtenir le nom du client
                client = self.client_controller.obtenir_client(
                    self.compte_controller.obtenir_compte(code_cpt).code_cli)
                nom_client = client.nom_complet() if client else "Client inconnu"
                
                self.hist_tree.insert('', tk.END, values=(
                    date_str,
                    code_cpt,
                    nom_client,
                    operation['type'],
                    montant_str,
                    f"{operation['solde_apres']:.3f}",
                    operation['description']
                ))
                
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement de l'historique: {e}")
    
    def show_retrait_form(self):
        """Raccourci pour afficher le formulaire de retrait."""
        self.notebook.select(0)  # Sélectionner l'onglet opérations
        self.operation_vars['type'].set('retrait')
    
    def show_versement_form(self):
        """Raccourci pour afficher le formulaire de versement."""
        self.notebook.select(0)  # Sélectionner l'onglet opérations
        self.operation_vars['type'].set('versement')