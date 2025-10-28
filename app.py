#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict, Any
from decimal import Decimal
from datetime import datetime
import json
import logging

# Configuration des logs
logging.basicConfig(level=logging.INFO)

# Configuration du chemin
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Import direct des modules sans utiliser les imports relatifs
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from decimal import Decimal
from datetime import datetime
from typing import Optional, Dict, Any, List
import json
import os


# === MODÈLES ===
class Client:
    def __init__(self, code_cli: int, nom: str, prenom: str, 
                 telephone: str = None, email: str = None, adresse: str = None):
        self.code_cli = code_cli
        self.nom = nom
        self.prenom = prenom
        self.telephone = telephone
        self.email = email
        self.adresse = adresse
        self.date_creation = datetime.now()
    
    def nom_complet(self) -> str:
        return f"{self.nom} {self.prenom}"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'code_cli': self.code_cli,
            'nom': self.nom,
            'prenom': self.prenom,
            'telephone': self.telephone,
            'email': self.email,
            'adresse': self.adresse,
            'date_creation': self.date_creation.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Client':
        client = cls(
            code_cli=data['code_cli'],
            nom=data['nom'],
            prenom=data['prenom'],
            telephone=data.get('telephone'),
            email=data.get('email'),
            adresse=data.get('adresse')
        )
        if 'date_creation' in data:
            client.date_creation = datetime.fromisoformat(data['date_creation'])
        return client


class Compte:
    SOLDE_MINIMUM = Decimal('250.000')
    RETRAIT_MAXIMUM = Decimal('500.000')
    
    def __init__(self, code_cpt: int, code_cli: int, solde_initial: Decimal = None):
        self.code_cpt = code_cpt
        self.code_cli = code_cli
        self.d_cpt = datetime.now()
        self.solde = solde_initial or self.SOLDE_MINIMUM
        self.historique = []
        self.actif = True
        
        if self.solde < self.SOLDE_MINIMUM:
            raise ValueError(f"Solde initial insuffisant. Minimum requis: {self.SOLDE_MINIMUM}")
    
    def effectuer_versement(self, montant: Decimal, description: str = "") -> bool:
        if montant <= 0:
            return False
        
        ancien_solde = self.solde
        self.solde += montant
        
        operation = {
            'date': datetime.now(),
            'type': 'versement',
            'montant': montant,
            'ancien_solde': ancien_solde,
            'nouveau_solde': self.solde,
            'description': description
        }
        self.historique.append(operation)
        return True
    
    def effectuer_retrait(self, montant: Decimal, description: str = "") -> bool:
        if montant <= 0 or montant > self.RETRAIT_MAXIMUM:
            return False
        
        if (self.solde - montant) < self.SOLDE_MINIMUM:
            return False
        
        ancien_solde = self.solde
        self.solde -= montant
        
        operation = {
            'date': datetime.now(),
            'type': 'retrait',
            'montant': montant,
            'ancien_solde': ancien_solde,
            'nouveau_solde': self.solde,
            'description': description
        }
        self.historique.append(operation)
        return True
    
    def peut_retirer(self, montant: Decimal) -> tuple:
        if montant <= 0:
            return False, "Montant invalide"
        if montant > self.RETRAIT_MAXIMUM:
            return False, f"Montant maximum autorisé: {self.RETRAIT_MAXIMUM} DT"
        if (self.solde - montant) < self.SOLDE_MINIMUM:
            return False, f"Solde minimum requis: {self.SOLDE_MINIMUM} DT"
        if not self.actif:
            return False, "Compte fermé"
        return True, "Retrait autorisé"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'code_cpt': self.code_cpt,
            'code_cli': self.code_cli,
            'd_cpt': self.d_cpt.isoformat(),
            'solde': str(self.solde),
            'actif': self.actif,
            'historique': [
                {
                    'date': op['date'].isoformat(),
                    'type': op['type'],
                    'montant': str(op['montant']),
                    'ancien_solde': str(op['ancien_solde']),
                    'nouveau_solde': str(op['nouveau_solde']),
                    'description': op['description']
                }
                for op in self.historique
            ]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Compte':
        compte = cls(
            code_cpt=data['code_cpt'],
            code_cli=data['code_cli'],
            solde_initial=Decimal(data['solde'])
        )
        compte.d_cpt = datetime.fromisoformat(data['d_cpt'])
        compte.actif = data['actif']
        
        compte.historique = []
        for op_data in data.get('historique', []):
            operation = {
                'date': datetime.fromisoformat(op_data['date']),
                'type': op_data['type'],
                'montant': Decimal(op_data['montant']),
                'ancien_solde': Decimal(op_data['ancien_solde']),
                'nouveau_solde': Decimal(op_data['nouveau_solde']),
                'description': op_data['description']
            }
            compte.historique.append(operation)
        
        return compte


# === GESTIONNAIRE DE BASE DE DONNÉES ===
class DatabaseManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.clients_file = os.path.join(data_dir, "clients.json")
        self.comptes_file = os.path.join(data_dir, "comptes.json")
        
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        self._init_files()
        self._clients_cache = {}
        self._comptes_cache = {}
        self._charger_donnees()
    
    def _init_files(self):
        if not os.path.exists(self.clients_file):
            with open(self.clients_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.comptes_file):
            with open(self.comptes_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
    
    def _charger_donnees(self):
        try:
            with open(self.clients_file, 'r', encoding='utf-8') as f:
                clients_data = json.load(f)
                self._clients_cache = {}
                for code_str, client_data in clients_data.items():
                    client = Client.from_dict(client_data)
                    self._clients_cache[int(code_str)] = client
        except:
            self._clients_cache = {}
        
        try:
            with open(self.comptes_file, 'r', encoding='utf-8') as f:
                comptes_data = json.load(f)
                self._comptes_cache = {}
                for code_str, compte_data in comptes_data.items():
                    compte = Compte.from_dict(compte_data)
                    self._comptes_cache[int(code_str)] = compte
        except:
            self._comptes_cache = {}
    
    def _sauvegarder_clients(self):
        clients_data = {}
        for code, client in self._clients_cache.items():
            clients_data[str(code)] = client.to_dict()
        
        with open(self.clients_file, 'w', encoding='utf-8') as f:
            json.dump(clients_data, f, ensure_ascii=False, indent=2)
    
    def _sauvegarder_comptes(self):
        comptes_data = {}
        for code, compte in self._comptes_cache.items():
            comptes_data[str(code)] = compte.to_dict()
        
        with open(self.comptes_file, 'w', encoding='utf-8') as f:
            json.dump(comptes_data, f, ensure_ascii=False, indent=2)
    
    # Méthodes clients
    def client_existe(self, code_cli: int) -> bool:
        return code_cli in self._clients_cache
    
    def sauvegarder_client(self, client: Client) -> bool:
        self._clients_cache[client.code_cli] = client
        self._sauvegarder_clients()
        return True
    
    def obtenir_client(self, code_cli: int) -> Optional[Client]:
        return self._clients_cache.get(code_cli)
    
    def lister_tous_clients(self) -> List[Client]:
        return list(self._clients_cache.values())
    
    # Méthodes comptes
    def compte_existe(self, code_cpt: int) -> bool:
        return code_cpt in self._comptes_cache
    
    def sauvegarder_compte(self, compte: Compte) -> bool:
        self._comptes_cache[compte.code_cpt] = compte
        self._sauvegarder_comptes()
        return True
    
    def obtenir_compte(self, code_cpt: int) -> Optional[Compte]:
        return self._comptes_cache.get(code_cpt)
    
    def modifier_compte(self, compte: Compte) -> bool:
        if compte.code_cpt in self._comptes_cache:
            self._comptes_cache[compte.code_cpt] = compte
            self._sauvegarder_comptes()
            return True
        return False
    
    def lister_tous_comptes(self) -> List[Compte]:
        return list(self._comptes_cache.values())


# === APPLICATION PRINCIPALE ===
class BankingApp:
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.root = tk.Tk()
        self.setup_gui()
        self.load_demo_data()
    
    def setup_gui(self):
        self.root.title("Système de Gestion Bancaire")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Header
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="Système de Gestion Bancaire",
            font=('Arial', 16, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        title_label.pack(pady=15)
        
        # Notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.create_client_tab()
        self.create_compte_tab()
        self.create_operation_tab()
    
    def create_client_tab(self):
        # Onglet Clients
        client_frame = ttk.Frame(self.notebook)
        self.notebook.add(client_frame, text="Gestion Clients")
        
        # Liste des clients
        list_frame = ttk.LabelFrame(client_frame, text="Liste des Clients", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('Code', 'Nom', 'Prénom', 'Téléphone', 'Email')
        self.client_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.client_tree.heading(col, text=col)
            self.client_tree.column(col, width=120)
        
        scrollbar_clients = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.client_tree.yview)
        self.client_tree.configure(yscrollcommand=scrollbar_clients.set)
        
        self.client_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_clients.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Boutons clients
        btn_frame_clients = ttk.Frame(client_frame)
        btn_frame_clients.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(btn_frame_clients, text="Actualiser", command=self.refresh_clients).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame_clients, text="Nouveau Client", command=self.nouveau_client).pack(side=tk.LEFT, padx=5)
    
    def create_compte_tab(self):
        # Onglet Comptes
        compte_frame = ttk.Frame(self.notebook)
        self.notebook.add(compte_frame, text="Gestion Comptes")
        
        # Liste des comptes
        list_frame = ttk.LabelFrame(compte_frame, text="Liste des Comptes", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('Code Compte', 'Client', 'Solde', 'Statut')
        self.compte_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.compte_tree.heading(col, text=col)
            self.compte_tree.column(col, width=150)
        
        scrollbar_comptes = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.compte_tree.yview)
        self.compte_tree.configure(yscrollcommand=scrollbar_comptes.set)
        
        self.compte_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_comptes.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Boutons comptes
        btn_frame_comptes = ttk.Frame(compte_frame)
        btn_frame_comptes.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(btn_frame_comptes, text="Actualiser", command=self.refresh_comptes).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame_comptes, text="Nouveau Compte", command=self.nouveau_compte).pack(side=tk.LEFT, padx=5)
    
    def create_operation_tab(self):
        # Onglet Opérations
        operation_frame = ttk.Frame(self.notebook)
        self.notebook.add(operation_frame, text="Opérations Bancaires")
        
        # Formulaire d'opération
        form_frame = ttk.LabelFrame(operation_frame, text="Effectuer une Opération", padding="10")
        form_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Code compte
        tk.Label(form_frame, text="Code Compte:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.code_compte_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.code_compte_var, width=20).grid(row=0, column=1, pady=5, padx=10, sticky=tk.W)
        
        # Type d'opération
        tk.Label(form_frame, text="Type:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.operation_type_var = tk.StringVar(value="versement")
        type_frame = tk.Frame(form_frame)
        type_frame.grid(row=1, column=1, pady=5, padx=10, sticky=tk.W)
        tk.Radiobutton(type_frame, text="Versement", variable=self.operation_type_var, value="versement").pack(side=tk.LEFT)
        tk.Radiobutton(type_frame, text="Retrait", variable=self.operation_type_var, value="retrait").pack(side=tk.LEFT, padx=20)
        
        # Montant
        tk.Label(form_frame, text="Montant (DT):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.montant_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.montant_var, width=20).grid(row=2, column=1, pady=5, padx=10, sticky=tk.W)
        
        # Description
        tk.Label(form_frame, text="Description:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.description_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.description_var, width=40).grid(row=3, column=1, pady=5, padx=10, sticky=tk.W)
        
        # Bouton exécuter
        tk.Button(form_frame, text="Exécuter Opération", command=self.executer_operation, 
                 bg='#27ae60', fg='white', font=('Arial', 10, 'bold')).grid(row=4, column=0, columnspan=2, pady=20)
        
        # Historique des opérations
        hist_frame = ttk.LabelFrame(operation_frame, text="Dernières Opérations", padding="10")
        hist_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ('Date', 'Compte', 'Type', 'Montant', 'Description')
        self.operation_tree = ttk.Treeview(hist_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.operation_tree.heading(col, text=col)
            self.operation_tree.column(col, width=120)
        
        scrollbar_ops = ttk.Scrollbar(hist_frame, orient=tk.VERTICAL, command=self.operation_tree.yview)
        self.operation_tree.configure(yscrollcommand=scrollbar_ops.set)
        
        self.operation_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_ops.pack(side=tk.RIGHT, fill=tk.Y)
    
    def load_demo_data(self):
        # Charger données de démo si base vide
        if not self.db_manager.lister_tous_clients():
            clients_demo = [
                (1001, "Dupont", "Jean", "21612345678", "jean.dupont@email.com"),
                (1002, "Martin", "Sophie", "21698765432", "sophie.martin@email.com"),
                (1003, "Ben Ali", "Ahmed", "21655555555", "ahmed.benali@email.com"),
                (1004, "Trabelsi", "Fatma", "21644444444", "fatma.trabelsi@email.com")
            ]
            
            for code_cli, nom, prenom, tel, email in clients_demo:
                client = Client(code_cli, nom, prenom, tel, email, f"Adresse {nom}")
                self.db_manager.sauvegarder_client(client)
            
            comptes_demo = [
                (5001, 1001, Decimal('1500.000')),
                (5002, 1002, Decimal('2750.500')),
                (5003, 1003, Decimal('892.250')),
                (5004, 1004, Decimal('3200.000'))
            ]
            
            for code_cpt, code_cli, solde in comptes_demo:
                compte = Compte(code_cpt, code_cli, solde)
                self.db_manager.sauvegarder_compte(compte)
        
        self.refresh_all()
    
    def refresh_clients(self):
        # Vider et recharger la liste des clients
        for item in self.client_tree.get_children():
            self.client_tree.delete(item)
        
        clients = self.db_manager.lister_tous_clients()
        clients.sort(key=lambda c: (c.nom, c.prenom))
        
        for client in clients:
            self.client_tree.insert('', tk.END, values=(
                client.code_cli,
                client.nom,
                client.prenom,
                client.telephone or '',
                client.email or ''
            ))
    
    def refresh_comptes(self):
        # Vider et recharger la liste des comptes
        for item in self.compte_tree.get_children():
            self.compte_tree.delete(item)
        
        comptes = self.db_manager.lister_tous_comptes()
        comptes.sort(key=lambda c: c.code_cpt)
        
        for compte in comptes:
            client = self.db_manager.obtenir_client(compte.code_cli)
            nom_client = client.nom_complet() if client else "Client inconnu"
            statut = "Actif" if compte.actif else "Fermé"
            
            self.compte_tree.insert('', tk.END, values=(
                compte.code_cpt,
                nom_client,
                f"{compte.solde:.3f} DT",
                statut
            ))
    
    def refresh_operations(self):
        # Vider et recharger les opérations
        for item in self.operation_tree.get_children():
            self.operation_tree.delete(item)
        
        # Récupérer toutes les opérations récentes
        operations = []
        comptes = self.db_manager.lister_tous_comptes()
        
        for compte in comptes:
            for op in compte.historique[-20:]:  # 20 dernières par compte
                operations.append({
                    'date': op['date'],
                    'compte': compte.code_cpt,
                    'type': op['type'],
                    'montant': op['montant'],
                    'description': op['description']
                })
        
        # Trier par date décroissante
        operations.sort(key=lambda x: x['date'], reverse=True)
        
        # Afficher les 50 dernières
        for op in operations[:50]:
            # Afficher les retraits en négatif et les versements en positif
            montant_affiche = -op['montant'] if op['type'] == 'retrait' else op['montant']
            self.operation_tree.insert('', tk.END, values=(
                op['date'].strftime("%d/%m %H:%M"),
                op['compte'],
                op['type'].title(),
                f"{montant_affiche:+.2f} DT",
                op['description']
            ))
    
    def refresh_all(self):
        self.refresh_clients()
        self.refresh_comptes()
        self.refresh_operations()
    
    def nouveau_client(self):
        # Fenêtre pour créer un nouveau client
        fenetre = tk.Toplevel(self.root)
        fenetre.title("Nouveau Client")
        fenetre.geometry("400x300")
        fenetre.transient(self.root)
        fenetre.grab_set()
        
        # Formulaire
        tk.Label(fenetre, text="Code Client:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        code_var = tk.StringVar(value=str(self.generer_code_client()))
        tk.Entry(fenetre, textvariable=code_var, width=20).grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(fenetre, text="Nom:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        nom_var = tk.StringVar()
        tk.Entry(fenetre, textvariable=nom_var, width=30).grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(fenetre, text="Prénom:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        prenom_var = tk.StringVar()
        tk.Entry(fenetre, textvariable=prenom_var, width=30).grid(row=2, column=1, padx=10, pady=5)
        
        tk.Label(fenetre, text="Téléphone:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        tel_var = tk.StringVar()
        tk.Entry(fenetre, textvariable=tel_var, width=30).grid(row=3, column=1, padx=10, pady=5)
        
        tk.Label(fenetre, text="Email:").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        email_var = tk.StringVar()
        tk.Entry(fenetre, textvariable=email_var, width=30).grid(row=4, column=1, padx=10, pady=5)
        
        def sauvegarder():
            try:
                code = int(code_var.get())
                nom = nom_var.get().strip()
                prenom = prenom_var.get().strip()
                
                if not nom or not prenom:
                    messagebox.showerror("Erreur", "Nom et prénom obligatoires")
                    return
                
                if self.db_manager.client_existe(code):
                    messagebox.showerror("Erreur", f"Client {code} existe déjà")
                    return
                
                client = Client(code, nom, prenom, tel_var.get().strip() or None, 
                              email_var.get().strip() or None, "")
                self.db_manager.sauvegarder_client(client)
                
                messagebox.showinfo("Succès", f"Client {nom} {prenom} créé avec succès")
                fenetre.destroy()
                self.refresh_clients()
                
            except ValueError:
                messagebox.showerror("Erreur", "Code client invalide")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur: {e}")
        
        tk.Button(fenetre, text="Créer Client", command=sauvegarder, 
                 bg='#2ecc71', fg='white').grid(row=5, column=0, columnspan=2, pady=20)
    
    def nouveau_compte(self):
        # Fenêtre pour créer un nouveau compte
        fenetre = tk.Toplevel(self.root)
        fenetre.title("Nouveau Compte")
        fenetre.geometry("400x250")
        fenetre.transient(self.root)
        fenetre.grab_set()
        
        tk.Label(fenetre, text="Code Compte:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        code_var = tk.StringVar(value=str(self.generer_code_compte()))
        tk.Entry(fenetre, textvariable=code_var, width=20).grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(fenetre, text="Code Client:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        client_var = tk.StringVar()
        client_combo = ttk.Combobox(fenetre, textvariable=client_var, width=25)
        
        # Remplir avec les clients existants
        clients = self.db_manager.lister_tous_clients()
        client_combo['values'] = [f"{c.code_cli} - {c.nom_complet()}" for c in clients]
        client_combo.grid(row=1, column=1, padx=10, pady=5)
        
        tk.Label(fenetre, text="Solde Initial (DT):").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        solde_var = tk.StringVar(value="250.000")
        tk.Entry(fenetre, textvariable=solde_var, width=20).grid(row=2, column=1, padx=10, pady=5)
        
        def sauvegarder():
            try:
                code_cpt = int(code_var.get())
                client_info = client_var.get()
                if not client_info:
                    messagebox.showerror("Erreur", "Sélectionnez un client")
                    return
                
                code_cli = int(client_info.split(' - ')[0])
                solde = Decimal(solde_var.get())
                
                if self.db_manager.compte_existe(code_cpt):
                    messagebox.showerror("Erreur", f"Compte {code_cpt} existe déjà")
                    return
                
                compte = Compte(code_cpt, code_cli, solde)
                self.db_manager.sauvegarder_compte(compte)
                
                messagebox.showinfo("Succès", f"Compte {code_cpt} créé avec succès")
                fenetre.destroy()
                self.refresh_comptes()
                
            except ValueError as e:
                messagebox.showerror("Erreur", f"Données invalides: {e}")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur: {e}")
        
        tk.Button(fenetre, text="Créer Compte", command=sauvegarder, 
                 bg='#2ecc71', fg='white').grid(row=3, column=0, columnspan=2, pady=20)
    
    def executer_operation(self):
        try:
            code_cpt = int(self.code_compte_var.get())
            type_op = self.operation_type_var.get()
            montant = Decimal(self.montant_var.get())
            description = self.description_var.get().strip() or f"{type_op.title()} depuis interface"
            
            compte = self.db_manager.obtenir_compte(code_cpt)
            if not compte:
                messagebox.showerror("Erreur", "Compte introuvable")
                return
            
            if not compte.actif:
                messagebox.showerror("Erreur", "Compte fermé")
                return
            
            success = False
            if type_op == "versement":
                success = compte.effectuer_versement(montant, description)
                if success:
                    self.db_manager.modifier_compte(compte)
                    messagebox.showinfo("Succès", f"Versement effectué\nNouveau solde: {compte.solde:.2f} DT")
                else:
                    messagebox.showerror("Erreur", "Impossible d'effectuer le versement")
            
            elif type_op == "retrait":
                peut_retirer, message = compte.peut_retirer(montant)
                if peut_retirer:
                    success = compte.effectuer_retrait(montant, description)
                    if success:
                        self.db_manager.modifier_compte(compte)
                        messagebox.showinfo("Succès", f"Retrait effectué\nNouveau solde: {compte.solde:.2f} DT")
                    else:
                        messagebox.showerror("Erreur", "Impossible d'effectuer le retrait")
                else:
                    messagebox.showerror("Erreur", message)
            
            if success:
                # Vider le formulaire
                self.montant_var.set("")
                self.description_var.set("")
                # Actualiser l'affichage
                self.refresh_comptes()
                self.refresh_operations()
            
        except ValueError:
            messagebox.showerror("Erreur", "Valeurs invalides")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur inattendue: {e}")
    
    def generer_code_client(self) -> int:
        clients = self.db_manager.lister_tous_clients()
        if not clients:
            return 1001
        return max(c.code_cli for c in clients) + 1
    
    def generer_code_compte(self) -> int:
        comptes = self.db_manager.lister_tous_comptes()
        if not comptes:
            return 5001
        return max(c.code_cpt for c in comptes) + 1
    
    def run(self):
        print("Système de Gestion Bancaire")
        print("Interface graphique chargée avec succès")
        print("Données sauvegardées automatiquement")
        self.root.mainloop()


def main():
    print("Système de Gestion Bancaire")
    print("=" * 40)
    
    try:
        app = BankingApp()
        app.run()
    except Exception as e:
        print(f"Erreur lors du lancement: {e}")
        messagebox.showerror("Erreur", f"Impossible de lancer l'application: {e}")


if __name__ == "__main__":
    main()