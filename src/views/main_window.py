import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from decimal import Decimal

try:
    from views.client_view import ClientView
    from views.compte_view import CompteView
    from views.operation_view import OperationView
except ImportError:
    # Imports relatifs si nécessaire
    from .client_view import ClientView
    from .compte_view import CompteView
    from .operation_view import OperationView


class MainWindow:
    def __init__(self, db_manager, client_controller, compte_controller, operation_controller):
        self.db_manager = db_manager
        self.client_controller = client_controller
        self.compte_controller = compte_controller
        self.operation_controller = operation_controller
        
        self.root = tk.Tk()
        self.setup_window()
        self.create_widgets()
        self.load_initial_data()
    
    def setup_window(self):
        self.root.title("Système de Gestion Bancaire")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Centrer la fenêtre
        self.center_window()
        
        # Style
        self.root.configure(bg='#f5f5f5')
        
        # Configuration du style ttk
        style = ttk.Style()
        style.theme_use('clam')
        
        # Gestion de la fermeture
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        # Barre de titre
        self.create_header()
        
        # Menu principal
        self.create_menu()
        
        # Zone de contenu avec onglets
        self.create_notebook()
        
        # Barre de statut
        self.create_statusbar()
    
    def create_header(self):
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Titre principal
        title_label = tk.Label(
            header_frame,
            text="Système de Gestion Bancaire",
            font=('Arial', 18, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        title_label.pack(pady=20)
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menu Fichier
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Fichier", menu=file_menu)
        file_menu.add_command(label="Sauvegarder", command=self.sauvegarder_donnees)
        file_menu.add_command(label="Recharger", command=self.recharger_donnees)
        file_menu.add_separator()
        file_menu.add_command(label="Quitter", command=self.on_closing)
        
        # Menu Affichage
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Affichage", menu=view_menu)
        view_menu.add_command(label="Actualiser tout", command=self.actualiser_tout)
        view_menu.add_command(label="Statistiques", command=self.afficher_statistiques)
        
        # Menu Aide
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Aide", menu=help_menu)
        help_menu.add_command(label="À propos", command=self.afficher_a_propos)
    
    def create_notebook(self):
        # Conteneur principal
        main_frame = tk.Frame(self.root, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Notebook pour les onglets
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Création des vues dans les onglets
        self.create_tabs()
    
    def create_tabs(self):
        # Onglet Clients
        self.client_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.client_frame, text="Gestion Clients")
        self.client_view = ClientView(self.client_frame, self.client_controller, self.compte_controller)
        
        # Onglet Comptes
        self.compte_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.compte_frame, text="Gestion Comptes")
        self.compte_view = CompteView(self.compte_frame, self.compte_controller, self.client_controller)
        
        # Onglet Opérations
        self.operation_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.operation_frame, text="Opérations")
        self.operation_view = OperationView(self.operation_frame, self.compte_controller, self.operation_controller)
        
        # Liaison des événements entre vues
        self.setup_view_communications()
    
    def setup_view_communications(self):
        # Permet aux vues de se rafraîchir mutuellement
        self.client_view.on_client_changed = self.on_client_changed
        self.compte_view.on_compte_changed = self.on_compte_changed
        self.operation_view.on_operation_performed = self.on_operation_performed
    
    def create_statusbar(self):
        self.statusbar_frame = tk.Frame(self.root, bg='#34495e', height=25)
        self.statusbar_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.statusbar_frame.pack_propagate(False)
        
        self.status_label = tk.Label(
            self.statusbar_frame,
            text="Prêt",
            bg='#34495e',
            fg='white',
            font=('Arial', 9)
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=2)
        
        # Informations sur la droite
        self.info_label = tk.Label(
            self.statusbar_frame,
            text="",
            bg='#34495e',
            fg='white',
            font=('Arial', 9)
        )
        self.info_label.pack(side=tk.RIGHT, padx=10, pady=2)
    
    def load_initial_data(self):
        # Chargement des données de démonstration si la base est vide
        if not self.client_controller.lister_clients():
            self.charger_donnees_demo()
        
        # Actualisation de l'affichage
        self.actualiser_tout()
        self.update_status("Application chargée avec succès")
    
    def charger_donnees_demo(self):
        # Clients de démonstration
        clients_demo = [
            (1001, "Dupont", "Jean", "21612345678", "jean.dupont@email.com", "123 Rue de la Paix, Tunis"),
            (1002, "Martin", "Sophie", "21698765432", "sophie.martin@email.com", "456 Avenue Bourguiba, Sfax"),
            (1003, "Ben Ali", "Ahmed", "21655555555", "ahmed.benali@email.com", "789 Rue Ibn Khaldoun, Sousse"),
            (1004, "Trabelsi", "Fatma", "21644444444", "fatma.trabelsi@email.com", "321 Avenue de la Liberté, Monastir")
        ]
        
        for code_cli, nom, prenom, tel, email, adresse in clients_demo:
            self.client_controller.ajouter_client(code_cli, nom, prenom, tel, email, adresse)
        
        # Comptes de démonstration
        comptes_demo = [
            (5001, 1001, Decimal('1500.000')),
            (5002, 1002, Decimal('2750.500')),
            (5003, 1003, Decimal('892.250')),
            (5004, 1004, Decimal('3200.000')),
            (5005, 1001, Decimal('500.000'))  # Deuxième compte pour Jean Dupont
        ]
        
        for code_cpt, code_cli, solde in comptes_demo:
            self.compte_controller.creer_compte(code_cpt, code_cli, solde)
        
        # Quelques opérations de démonstration
        operations_demo = [
            (5001, "versement", Decimal('300.000'), "Versement salaire"),
            (5001, "retrait", Decimal('150.000'), "Retrait distributeur"),
            (5002, "versement", Decimal('500.000'), "Versement client"),
            (5003, "retrait", Decimal('100.000'), "Achat supermarché"),
            (5004, "versement", Decimal('1000.000'), "Bonus annuel"),
            (5005, "versement", Decimal('200.000'), "Économies")
        ]
        
        for code_cpt, type_op, montant, desc in operations_demo:
            if type_op == "versement":
                self.compte_controller.effectuer_versement(code_cpt, montant, desc)
            elif type_op == "retrait":
                self.compte_controller.effectuer_retrait(code_cpt, montant, desc)
    
    def actualiser_tout(self):
        # Actualise toutes les vues
        if hasattr(self, 'client_view'):
            self.client_view.actualiser()
        if hasattr(self, 'compte_view'):
            self.compte_view.actualiser()
        if hasattr(self, 'operation_view'):
            self.operation_view.actualiser()
        
        # Mise à jour des informations de statut
        self.update_info_status()
    
    def update_status(self, message: str):
        self.status_label.config(text=message)
        # Auto-effacement après 5 secondes
        self.root.after(5000, lambda: self.status_label.config(text="Prêt"))
    
    def update_info_status(self):
        # Affichage des statistiques dans la barre de statut
        stats = self.db_manager.obtenir_statistiques_globales()
        info_text = f"Clients: {stats['total_clients']} | Comptes: {stats['comptes_actifs']} | Solde total: {stats['solde_total_banque']:.2f} DT"
        self.info_label.config(text=info_text)
    
    # Callbacks pour la communication entre vues
    def on_client_changed(self):
        # Un client a été modifié, actualiser les vues concernées
        if hasattr(self, 'compte_view'):
            self.compte_view.actualiser()
        self.update_info_status()
    
    def on_compte_changed(self):
        # Un compte a été modifié, actualiser les vues concernées
        if hasattr(self, 'operation_view'):
            self.operation_view.actualiser()
        self.update_info_status()
    
    def on_operation_performed(self):
        # Une opération a été effectuée, actualiser toutes les vues
        self.actualiser_tout()
    
    # Actions des menus
    def sauvegarder_donnees(self):
        try:
            self.db_manager.sauvegarder_tout()
            self.update_status("Données sauvegardées avec succès")
            messagebox.showinfo("Sauvegarde", "Toutes les données ont été sauvegardées")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde: {e}")
    
    def recharger_donnees(self):
        try:
            self.db_manager.recharger_donnees()
            self.actualiser_tout()
            self.update_status("Données rechargées depuis les fichiers")
            messagebox.showinfo("Rechargement", "Données rechargées avec succès")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du rechargement: {e}")
    
    def afficher_statistiques(self):
        # Fenêtre popup avec les statistiques détaillées
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistiques du système")
        stats_window.geometry("500x400")
        stats_window.transient(self.root)
        stats_window.grab_set()
        
        # Récupération des statistiques
        stats_globales = self.db_manager.obtenir_statistiques_globales()
        stats_operations = self.operation_controller.calculer_statistiques_operations()
        
        # Affichage des statistiques
        text_widget = tk.Text(stats_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        stats_text = f"""STATISTIQUES DU SYSTÈME
{"="*50}

DONNÉES GÉNÉRALES:
• Total clients: {stats_globales['total_clients']}
• Total comptes: {stats_globales['total_comptes']}
• Comptes actifs: {stats_globales['comptes_actifs']}
• Comptes fermés: {stats_globales['comptes_fermes']}
• Solde total banque: {stats_globales['solde_total_banque']:.2f} DT

OPÉRATIONS:
• Total opérations: {stats_operations['total_operations']}
• Versements effectués: {stats_operations['total_versements']}
• Retraits effectués: {stats_operations['total_retraits']}
• Montant total versé: {stats_operations['montant_total_verse']:.2f} DT
• Montant total retiré: {stats_operations['montant_total_retire']:.2f} DT
• Versement moyen: {stats_operations['moyenne_versement']:.2f} DT
• Retrait moyen: {stats_operations['moyenne_retrait']:.2f} DT

Dernière mise à jour: {stats_globales['date_maj'][:19]}
"""
        
        text_widget.insert(tk.END, stats_text)
        text_widget.config(state=tk.DISABLED)
        
        # Bouton fermer
        tk.Button(stats_window, text="Fermer", command=stats_window.destroy).pack(pady=10)
    
    def afficher_a_propos(self):
        messagebox.showinfo(
            "À propos",
            "Système de Gestion Bancaire\n\n"
            "Version 1.0\n"
            "Développé avec Python et Tkinter\n\n"
            "Fonctionnalités:\n"
            "• Gestion des clients\n"
            "• Gestion des comptes\n"
            "• Opérations bancaires\n"
            "• Suivi des transactions\n\n"
            "Projet académique - ING2"
        )
    
    def on_closing(self):
        # Confirmation avant fermeture
        if messagebox.askokcancel("Quitter", "Voulez-vous vraiment quitter l'application?"):
            # Sauvegarde automatique
            try:
                self.db_manager.sauvegarder_tout()
            except:
                pass
            
            self.root.destroy()
    
    def run(self):
        self.update_status("Application démarrée")
        self.root.mainloop()