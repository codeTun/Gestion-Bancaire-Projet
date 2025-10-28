"""
Gestionnaire de données en mémoire pour le mode démonstration.

Ce module fournit une implémentation en mémoire du gestionnaire
de base de données pour les cas où PostgreSQL n'est pas disponible.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal
import logging

from ..models.client import Client
from ..models.compte import Compte


class MockDatabaseManager:
    """
    Gestionnaire de base de données en mémoire pour le mode démonstration.
    """
    
    def __init__(self):
        """
        Initialise le gestionnaire de données en mémoire.
        """
        self.clients = {}  # Dict[int, Client]
        self.comptes = {}  # Dict[int, Compte]
        self.operations = {}  # Dict[int, List[Dict]]
        self.logger = logging.getLogger(__name__)
        
        # Initialiser avec des données de démonstration
        self.init_demo_data()
    
    def init_demo_data(self):
        """Initialise des données de démonstration."""
        try:
            # Clients de démonstration
            demo_clients = [
                Client(1, "Dupont", "Jean", "21612345678", "jean.dupont@email.com", "123 Rue de la Paix, Tunis"),
                Client(2, "Martin", "Marie", "21687654321", "marie.martin@email.com", "456 Avenue Bourguiba, Sfax"),
                Client(3, "Ben Ahmed", "Ahmed", "21654321987", "ahmed.benahmed@email.com", "789 Rue de la République, Sousse")
            ]
            
            for client in demo_clients:
                self.clients[client.code_cli] = client
            
            # Comptes de démonstration
            demo_comptes = [
                Compte(100001, 1, Decimal('1500.000')),
                Compte(100002, 1, Decimal('250.000')),
                Compte(100003, 2, Decimal('3000.000')),
                Compte(100004, 3, Decimal('750.000'))
            ]
            
            for compte in demo_comptes:
                self.comptes[compte.code_cpt] = compte
                # Ajouter quelques opérations de démonstration
                compte.verser(Decimal('500.000'), "Versement initial démo")
                compte.retirer(Decimal('100.000'), "Retrait démo")
            
            self.logger.info("Données de démonstration initialisées")
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'initialisation des données démo: {e}")
    
    def test_connection(self) -> bool:
        """
        Teste la connexion (toujours True pour le mode démo).
        
        Returns:
            bool: True
        """
        return True
    
    def init_database(self) -> bool:
        """
        Initialise la base de données (toujours True pour le mode démo).
        
        Returns:
            bool: True
        """
        return True
    
    # Méthodes pour les clients
    def ajouter_client(self, client: Client) -> bool:
        """
        Ajoute un client en mémoire.
        
        Args:
            client (Client): Client à ajouter
            
        Returns:
            bool: True si l'ajout réussit
        """
        try:
            if client.code_cli in self.clients:
                return False
            
            self.clients[client.code_cli] = client
            self.logger.info(f"Client {client.code_cli} ajouté en mémoire")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du client: {e}")
            return False
    
    def modifier_client(self, client: Client) -> bool:
        """
        Modifie un client en mémoire.
        
        Args:
            client (Client): Client modifié
            
        Returns:
            bool: True si la modification réussit
        """
        try:
            if client.code_cli not in self.clients:
                return False
            
            self.clients[client.code_cli] = client
            self.logger.info(f"Client {client.code_cli} modifié en mémoire")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la modification du client: {e}")
            return False
    
    def supprimer_client(self, code_cli: int) -> bool:
        """
        Supprime un client de la mémoire.
        
        Args:
            code_cli (int): Code du client à supprimer
            
        Returns:
            bool: True si la suppression réussit
        """
        try:
            if code_cli not in self.clients:
                return False
            
            # Vérifier s'il a des comptes actifs
            comptes_client = [c for c in self.comptes.values() if c.code_cli == code_cli and c.actif]
            if comptes_client:
                return False
            
            del self.clients[code_cli]
            
            # Supprimer tous les comptes fermés du client
            comptes_a_supprimer = [code_cpt for code_cpt, compte in self.comptes.items() 
                                 if compte.code_cli == code_cli]
            for code_cpt in comptes_a_supprimer:
                del self.comptes[code_cpt]
                if code_cpt in self.operations:
                    del self.operations[code_cpt]
            
            self.logger.info(f"Client {code_cli} supprimé de la mémoire")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la suppression du client: {e}")
            return False
    
    def obtenir_client(self, code_cli: int) -> Optional[Client]:
        """
        Récupère un client par son code.
        
        Args:
            code_cli (int): Code du client
            
        Returns:
            Optional[Client]: Client trouvé ou None
        """
        return self.clients.get(code_cli)
    
    def lister_clients(self) -> List[Client]:
        """
        Récupère tous les clients triés par nom.
        
        Returns:
            List[Client]: Liste des clients
        """
        clients = list(self.clients.values())
        return sorted(clients, key=lambda c: (c.nom, c.prenom))
    
    # Méthodes pour les comptes
    def ajouter_compte(self, compte: Compte) -> bool:
        """
        Ajoute un compte en mémoire.
        
        Args:
            compte (Compte): Compte à ajouter
            
        Returns:
            bool: True si l'ajout réussit
        """
        try:
            if compte.code_cpt in self.comptes:
                return False
            
            # Vérifier que le client existe
            if compte.code_cli not in self.clients:
                return False
            
            self.comptes[compte.code_cpt] = compte
            self.logger.info(f"Compte {compte.code_cpt} ajouté en mémoire")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du compte: {e}")
            return False
    
    def modifier_compte(self, compte: Compte) -> bool:
        """
        Modifie un compte en mémoire.
        
        Args:
            compte (Compte): Compte modifié
            
        Returns:
            bool: True si la modification réussit
        """
        try:
            if compte.code_cpt not in self.comptes:
                return False
            
            self.comptes[compte.code_cpt] = compte
            self.logger.info(f"Compte {compte.code_cpt} modifié en mémoire")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la modification du compte: {e}")
            return False
    
    def ajouter_operation(self, code_cpt: int, type_operation: str, 
                         montant: Decimal, solde_apres: Decimal, description: str) -> bool:
        """
        Ajoute une opération à l'historique en mémoire.
        
        Args:
            code_cpt (int): Code du compte
            type_operation (str): Type d'opération
            montant (Decimal): Montant de l'opération
            solde_apres (Decimal): Solde après opération
            description (str): Description
            
        Returns:
            bool: True si l'ajout réussit
        """
        try:
            if code_cpt not in self.operations:
                self.operations[code_cpt] = []
            
            operation = {
                'date': datetime.now(),
                'type': type_operation,
                'montant': montant,
                'solde_apres': solde_apres,
                'description': description
            }
            
            self.operations[code_cpt].append(operation)
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout de l'opération: {e}")
            return False
    
    def obtenir_compte(self, code_cpt: int) -> Optional[Compte]:
        """
        Récupère un compte par son code.
        
        Args:
            code_cpt (int): Code du compte
            
        Returns:
            Optional[Compte]: Compte trouvé ou None
        """
        return self.comptes.get(code_cpt)
    
    def lister_comptes(self, code_cli: Optional[int] = None) -> List[Compte]:
        """
        Récupère tous les comptes ou ceux d'un client spécifique.
        
        Args:
            code_cli (int, optional): Code du client pour filtrer
            
        Returns:
            List[Compte]: Liste des comptes
        """
        comptes = list(self.comptes.values())
        
        if code_cli is not None:
            comptes = [c for c in comptes if c.code_cli == code_cli]
        
        return sorted(comptes, key=lambda c: c.d_cpt, reverse=True)