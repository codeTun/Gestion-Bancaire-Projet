"""
Interface de gestion des clients.

Ce module contient l'interface graphique pour la gestion
des clients du système bancaire.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from decimal import Decimal

from ..controllers.client_controller import ClientController
from ..controllers.compte_controller import CompteController
from ..utils.validators import ValidationError


class ClientView:
    """
    Vue pour la gestion des clients.
    """
    
    def __init__(self, parent_frame, client_controller: ClientController, 
                 compte_controller: Optional[CompteController] = None):
        """
        Initialise la vue clients.
        
        Args:
            parent_frame: Frame parent
            client_controller: Contrôleur des clients
            compte_controller: Contrôleur des comptes (optionnel)
        """
        self.parent_frame = parent_frame
        self.client_controller = client_controller
        self.compte_controller = compte_controller
        
        self.setup_ui()
        self.refresh_client_list()
    
    def setup_ui(self):
        """Configure l'interface utilisateur."""
        # Titre
        title_label = ttk.Label(
            self.parent_frame,
            text="👥 Gestion des Clients",
            font=('Helvetica', 18, 'bold')
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Frame principal avec deux colonnes
        main_frame = ttk.Frame(self.parent_frame)
        main_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Frame de gauche - Liste des clients
        self.setup_client_list(main_frame)
        
        # Frame de droite - Formulaire
        self.setup_client_form(main_frame)
    
    def setup_client_list(self, parent):
        """Configure la liste des clients."""
        list_frame = ttk.LabelFrame(parent, text="📋 Liste des Clients", padding="10")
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
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, placeholder_text="Rechercher un client...")
        search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Treeview pour la liste des clients
        columns = ('Code', 'Nom', 'Prénom', 'Téléphone', 'Email')
        self.client_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # Configuration des colonnes
        self.client_tree.heading('Code', text='Code')
        self.client_tree.heading('Nom', text='Nom')
        self.client_tree.heading('Prénom', text='Prénom')
        self.client_tree.heading('Téléphone', text='Téléphone')
        self.client_tree.heading('Email', text='Email')
        
        self.client_tree.column('Code', width=80, minwidth=60)
        self.client_tree.column('Nom', width=120, minwidth=100)
        self.client_tree.column('Prénom', width=120, minwidth=100)
        self.client_tree.column('Téléphone', width=120, minwidth=100)
        self.client_tree.column('Email', width=150, minwidth=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.client_tree.yview)
        self.client_tree.configure(yscrollcommand=scrollbar.set)
        
        self.client_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Événements
        self.client_tree.bind('<<TreeviewSelect>>', self.on_client_selected)
        self.client_tree.bind('<Double-1>', self.on_client_double_click)
        
        # Boutons d'action
        button_frame = ttk.Frame(list_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        
        ttk.Button(button_frame, text="➕ Nouveau", command=self.show_add_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="✏️ Modifier", command=self.show_edit_form).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🗑️ Supprimer", command=self.delete_client).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🔄 Actualiser", command=self.refresh_client_list).pack(side=tk.LEFT)
    
    def setup_client_form(self, parent):
        """Configure le formulaire client."""
        self.form_frame = ttk.LabelFrame(parent, text="📝 Informations Client", padding="10")
        self.form_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # Variables du formulaire
        self.form_vars = {
            'code_cli': tk.StringVar(),
            'nom': tk.StringVar(),
            'prenom': tk.StringVar(),
            'telephone': tk.StringVar(),
            'email': tk.StringVar(),
            'adresse': tk.StringVar()
        }
        
        # Mode du formulaire (add/edit/view)
        self.form_mode = tk.StringVar(value='view')
        
        # Création des champs
        row = 0
        
        # Code client
        ttk.Label(self.form_frame, text="Code Client:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.code_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['code_cli'], state='readonly')
        self.code_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Nom
        ttk.Label(self.form_frame, text="Nom *:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.nom_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['nom'])
        self.nom_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Prénom
        ttk.Label(self.form_frame, text="Prénom *:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.prenom_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['prenom'])
        self.prenom_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Téléphone
        ttk.Label(self.form_frame, text="Téléphone:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.telephone_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['telephone'])
        self.telephone_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Email
        ttk.Label(self.form_frame, text="Email:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.email_entry = ttk.Entry(self.form_frame, textvariable=self.form_vars['email'])
        self.email_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Adresse
        ttk.Label(self.form_frame, text="Adresse:").grid(row=row, column=0, sticky=tk.W, pady=2)
        self.adresse_text = tk.Text(self.form_frame, height=3, width=30)
        self.adresse_text.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        row += 1
        
        # Boutons du formulaire
        self.button_frame = ttk.Frame(self.form_frame)
        self.button_frame.grid(row=row, column=0, columnspan=2, pady=(20, 0))
        
        self.save_button = ttk.Button(self.button_frame, text="💾 Enregistrer", command=self.save_client)
        self.cancel_button = ttk.Button(self.button_frame, text="❌ Annuler", command=self.cancel_form)
        
        # Configuration du redimensionnement
        self.form_frame.columnconfigure(1, weight=1)
        
        # Initialiser en mode visualisation
        self.set_form_mode('view')
        
        # Afficher les comptes du client sélectionné
        self.setup_client_accounts_view()
    
    def setup_client_accounts_view(self):
        """Affiche les comptes du client sélectionné."""
        if not self.compte_controller:
            return
        
        accounts_frame = ttk.LabelFrame(self.form_frame, text="💳 Comptes du Client", padding="5")
        accounts_frame.grid(row=10, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(20, 0))
        accounts_frame.columnconfigure(0, weight=1)
        
        # Treeview pour les comptes
        columns = ('Code', 'Solde', 'État', 'Date Ouverture')
        self.accounts_tree = ttk.Treeview(accounts_frame, columns=columns, show='headings', height=4)
        
        self.accounts_tree.heading('Code', text='Code Compte')
        self.accounts_tree.heading('Solde', text='Solde (DT)')
        self.accounts_tree.heading('État', text='État')
        self.accounts_tree.heading('Date Ouverture', text='Ouverture')
        
        self.accounts_tree.column('Code', width=100)
        self.accounts_tree.column('Solde', width=100)
        self.accounts_tree.column('État', width=80)
        self.accounts_tree.column('Date Ouverture', width=120)
        
        self.accounts_tree.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Scrollbar pour les comptes
        accounts_scrollbar = ttk.Scrollbar(accounts_frame, orient=tk.VERTICAL, command=self.accounts_tree.yview)
        self.accounts_tree.configure(yscrollcommand=accounts_scrollbar.set)
        accounts_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
    
    def set_form_mode(self, mode: str):
        """
        Change le mode du formulaire.
        
        Args:
            mode (str): 'add', 'edit', ou 'view'
        """
        self.form_mode.set(mode)
        
        if mode == 'view':
            # Mode visualisation - tous les champs en lecture seule
            self.nom_entry.config(state='readonly')
            self.prenom_entry.config(state='readonly')
            self.telephone_entry.config(state='readonly')
            self.email_entry.config(state='readonly')
            self.adresse_text.config(state='disabled')
            
            # Masquer les boutons
            self.save_button.pack_forget()
            self.cancel_button.pack_forget()
            
        else:
            # Mode édition ou ajout
            self.nom_entry.config(state='normal')
            self.prenom_entry.config(state='normal')
            self.telephone_entry.config(state='normal')
            self.email_entry.config(state='normal')
            self.adresse_text.config(state='normal')
            
            # Afficher les boutons
            self.save_button.pack(side=tk.LEFT, padx=(0, 5))
            self.cancel_button.pack(side=tk.LEFT)
        
        if mode == 'add':
            self.code_entry.config(state='normal')
            # Générer un nouveau code client
            nouveau_code = self.client_controller.generer_code_client_suivant()
            self.form_vars['code_cli'].set(str(nouveau_code))
            self.code_entry.config(state='readonly')
        else:
            self.code_entry.config(state='readonly')
    
    def clear_form(self):
        """Vide le formulaire."""
        for var in self.form_vars.values():
            var.set('')
        
        self.adresse_text.delete('1.0', tk.END)
        
        # Vider la liste des comptes
        if hasattr(self, 'accounts_tree'):
            for item in self.accounts_tree.get_children():
                self.accounts_tree.delete(item)
    
    def load_client_data(self, client):
        """
        Charge les données d'un client dans le formulaire.
        
        Args:
            client: Instance de Client
        """
        self.form_vars['code_cli'].set(str(client.code_cli))
        self.form_vars['nom'].set(client.nom)
        self.form_vars['prenom'].set(client.prenom)
        self.form_vars['telephone'].set(client.telephone or '')
        self.form_vars['email'].set(client.email or '')
        
        self.adresse_text.delete('1.0', tk.END)
        if client.adresse:
            self.adresse_text.insert('1.0', client.adresse)
        
        # Charger les comptes du client
        self.load_client_accounts(client.code_cli)
    
    def load_client_accounts(self, code_cli: int):
        """
        Charge les comptes d'un client.
        
        Args:
            code_cli (int): Code du client
        """
        if not self.compte_controller or not hasattr(self, 'accounts_tree'):
            return
        
        # Vider la liste actuelle
        for item in self.accounts_tree.get_children():
            self.accounts_tree.delete(item)
        
        # Charger les comptes
        comptes = self.compte_controller.lister_comptes(code_cli)
        
        for compte in comptes:
            statut = "Actif" if compte.actif else "Fermé"
            date_str = compte.d_cpt.strftime("%d/%m/%Y")
            
            self.accounts_tree.insert('', tk.END, values=(
                compte.code_cpt,
                f"{compte.solde:.3f}",
                statut,
                date_str
            ))
    
    def refresh_client_list(self):
        """Actualise la liste des clients."""
        # Vider la liste actuelle
        for item in self.client_tree.get_children():
            self.client_tree.delete(item)
        
        # Récupérer et afficher les clients
        clients = self.client_controller.lister_clients()
        
        for client in clients:
            self.client_tree.insert('', tk.END, values=(
                client.code_cli,
                client.nom,
                client.prenom,
                client.telephone or '',
                client.email or ''
            ))
    
    def on_search_changed(self, *args):
        """Gère la recherche en temps réel."""
        search_term = self.search_var.get()
        
        # Vider la liste actuelle
        for item in self.client_tree.get_children():
            self.client_tree.delete(item)
        
        # Effectuer la recherche
        if search_term.strip():
            clients = self.client_controller.rechercher_clients(search_term)
        else:
            clients = self.client_controller.lister_clients()
        
        # Afficher les résultats
        for client in clients:
            self.client_tree.insert('', tk.END, values=(
                client.code_cli,
                client.nom,
                client.prenom,
                client.telephone or '',
                client.email or ''
            ))
    
    def on_client_selected(self, event):
        """Gère la sélection d'un client."""
        selection = self.client_tree.selection()
        if not selection:
            self.clear_form()
            return
        
        item = self.client_tree.item(selection[0])
        code_cli = int(item['values'][0])
        
        # Charger le client complet
        client = self.client_controller.obtenir_client(code_cli)
        if client:
            self.load_client_data(client)
            self.set_form_mode('view')
    
    def on_client_double_click(self, event):
        """Gère le double-clic sur un client."""
        if self.client_tree.selection():
            self.show_edit_form()
    
    def show_add_form(self):
        """Affiche le formulaire d'ajout."""
        self.clear_form()
        self.set_form_mode('add')
        self.nom_entry.focus()
    
    def show_edit_form(self):
        """Affiche le formulaire de modification."""
        if not self.client_tree.selection():
            messagebox.showwarning("Sélection", "Veuillez sélectionner un client à modifier")
            return
        
        self.set_form_mode('edit')
        self.nom_entry.focus()
    
    def save_client(self):
        """Sauvegarde le client."""
        try:
            # Récupérer les données du formulaire
            code_cli = int(self.form_vars['code_cli'].get())
            nom = self.form_vars['nom'].get().strip()
            prenom = self.form_vars['prenom'].get().strip()
            telephone = self.form_vars['telephone'].get().strip() or None
            email = self.form_vars['email'].get().strip() or None
            adresse = self.adresse_text.get('1.0', tk.END).strip() or None
            
            if self.form_mode.get() == 'add':
                # Ajouter un nouveau client
                success, message = self.client_controller.ajouter_client(
                    code_cli, nom, prenom, telephone, email, adresse
                )
            else:
                # Modifier un client existant
                success, message = self.client_controller.modifier_client(
                    code_cli, nom, prenom, telephone, email, adresse
                )
            
            if success:
                messagebox.showinfo("Succès", message)
                self.refresh_client_list()
                self.set_form_mode('view')
                
                # Resélectionner le client
                for item in self.client_tree.get_children():
                    if self.client_tree.item(item)['values'][0] == code_cli:
                        self.client_tree.selection_set(item)
                        break
            else:
                messagebox.showerror("Erreur", message)
                
        except ValueError as e:
            messagebox.showerror("Erreur", f"Code client invalide: {e}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")
    
    def cancel_form(self):
        """Annule l'édition du formulaire."""
        self.set_form_mode('view')
        
        # Recharger les données si un client est sélectionné
        selection = self.client_tree.selection()
        if selection:
            self.on_client_selected(None)
        else:
            self.clear_form()
    
    def delete_client(self):
        """Supprime le client sélectionné."""
        selection = self.client_tree.selection()
        if not selection:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un client à supprimer")
            return
        
        item = self.client_tree.item(selection[0])
        code_cli = int(item['values'][0])
        nom_client = f"{item['values'][2]} {item['values'][1]}"
        
        # Confirmation
        if not messagebox.askyesno("Confirmation", 
                                  f"Êtes-vous sûr de vouloir supprimer le client {nom_client} ?"):
            return
        
        # Supprimer le client
        success, message = self.client_controller.supprimer_client(code_cli)
        
        if success:
            messagebox.showinfo("Succès", message)
            self.refresh_client_list()
            self.clear_form()
            self.set_form_mode('view')
        else:
            messagebox.showerror("Erreur", message)