"""
Module de gestion de base de données PostgreSQL pour le système bancaire.

Ce module fournit une interface pour interagir avec PostgreSQL
pour persister les données des clients et comptes.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

import psycopg2
import psycopg2.extras
from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal
import logging
from contextlib import contextmanager

from ..models.client import Client
from ..models.compte import Compte


class DatabaseManager:
    """
    Gestionnaire de base de données PostgreSQL pour le système bancaire.
    """
    
    def __init__(self, host: str = "localhost", port: int = 5432, 
                 database: str = "banque_db", user: str = "postgres", 
                 password: str = "password"):
        """
        Initialise le gestionnaire de base de données.
        
        Args:
            host (str): Adresse du serveur PostgreSQL
            port (int): Port de connexion
            database (str): Nom de la base de données
            user (str): Nom d'utilisateur
            password (str): Mot de passe
        """
        self.connection_params = {
            'host': host,
            'port': port,
            'database': database,
            'user': user,
            'password': password
        }
        self.logger = logging.getLogger(__name__)
        
    @contextmanager
    def get_connection(self):
        """
        Gestionnaire de contexte pour les connexions à la base de données.
        
        Yields:
            psycopg2.connection: Connexion à la base de données
        """
        conn = None
        try:
            conn = psycopg2.connect(**self.connection_params)
            yield conn
        except psycopg2.Error as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Erreur de base de données: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def init_database(self) -> bool:
        """
        Initialise les tables de la base de données.
        
        Returns:
            bool: True si l'initialisation réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    # Table des clients
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS clients (
                            code_cli SERIAL PRIMARY KEY,
                            nom VARCHAR(100) NOT NULL,
                            prenom VARCHAR(100) NOT NULL,
                            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            telephone VARCHAR(20),
                            email VARCHAR(255),
                            adresse TEXT
                        )
                    """)
                    
                    # Table des comptes
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS comptes (
                            code_cpt SERIAL PRIMARY KEY,
                            code_cli INTEGER REFERENCES clients(code_cli) ON DELETE CASCADE,
                            d_cpt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            solde DECIMAL(15,3) NOT NULL DEFAULT 0,
                            actif BOOLEAN DEFAULT TRUE
                        )
                    """)
                    
                    # Table des opérations
                    cursor.execute("""
                        CREATE TABLE IF NOT EXISTS operations (
                            id SERIAL PRIMARY KEY,
                            code_cpt INTEGER REFERENCES comptes(code_cpt) ON DELETE CASCADE,
                            date_operation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            type_operation VARCHAR(20) NOT NULL,
                            montant DECIMAL(15,3) NOT NULL,
                            solde_apres DECIMAL(15,3) NOT NULL,
                            description TEXT
                        )
                    """)
                    
                    # Index pour améliorer les performances
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS idx_comptes_client 
                        ON comptes(code_cli)
                    """)
                    
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS idx_operations_compte 
                        ON operations(code_cpt)
                    """)
                    
                    conn.commit()
                    self.logger.info("Base de données initialisée avec succès")
                    return True
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de l'initialisation: {e}")
            return False
    
    # Méthodes pour les clients
    def ajouter_client(self, client: Client) -> bool:
        """
        Ajoute un client à la base de données.
        
        Args:
            client (Client): Client à ajouter
            
        Returns:
            bool: True si l'ajout réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO clients (code_cli, nom, prenom, date_creation, telephone, email, adresse)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (
                        client.code_cli, client.nom, client.prenom,
                        client.date_creation, client.telephone, client.email, client.adresse
                    ))
                    conn.commit()
                    return True
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du client: {e}")
            return False
    
    def modifier_client(self, client: Client) -> bool:
        """
        Modifie un client dans la base de données.
        
        Args:
            client (Client): Client modifié
            
        Returns:
            bool: True si la modification réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        UPDATE clients 
                        SET nom=%s, prenom=%s, telephone=%s, email=%s, adresse=%s
                        WHERE code_cli=%s
                    """, (
                        client.nom, client.prenom, client.telephone,
                        client.email, client.adresse, client.code_cli
                    ))
                    conn.commit()
                    return cursor.rowcount > 0
        except Exception as e:
            self.logger.error(f"Erreur lors de la modification du client: {e}")
            return False
    
    def supprimer_client(self, code_cli: int) -> bool:
        """
        Supprime un client de la base de données.
        
        Args:
            code_cli (int): Code du client à supprimer
            
        Returns:
            bool: True si la suppression réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("DELETE FROM clients WHERE code_cli=%s", (code_cli,))
                    conn.commit()
                    return cursor.rowcount > 0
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
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cursor:
                    cursor.execute("""
                        SELECT * FROM clients WHERE code_cli=%s
                    """, (code_cli,))
                    row = cursor.fetchone()
                    
                    if row:
                        client = Client(
                            code_cli=row['code_cli'],
                            nom=row['nom'],
                            prenom=row['prenom'],
                            telephone=row['telephone'],
                            email=row['email'],
                            adresse=row['adresse']
                        )
                        client.date_creation = row['date_creation']
                        return client
                    return None
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération du client: {e}")
            return None
    
    def lister_clients(self) -> List[Client]:
        """
        Récupère tous les clients triés par nom.
        
        Returns:
            List[Client]: Liste des clients
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cursor:
                    cursor.execute("""
                        SELECT * FROM clients ORDER BY nom, prenom
                    """)
                    rows = cursor.fetchall()
                    
                    clients = []
                    for row in rows:
                        client = Client(
                            code_cli=row['code_cli'],
                            nom=row['nom'],
                            prenom=row['prenom'],
                            telephone=row['telephone'],
                            email=row['email'],
                            adresse=row['adresse']
                        )
                        client.date_creation = row['date_creation']
                        clients.append(client)
                    
                    return clients
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des clients: {e}")
            return []
    
    # Méthodes pour les comptes
    def ajouter_compte(self, compte: Compte) -> bool:
        """
        Ajoute un compte à la base de données.
        
        Args:
            compte (Compte): Compte à ajouter
            
        Returns:
            bool: True si l'ajout réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    # Ajouter le compte
                    cursor.execute("""
                        INSERT INTO comptes (code_cpt, code_cli, d_cpt, solde, actif)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        compte.code_cpt, compte.code_cli, compte.d_cpt,
                        compte.solde, compte.actif
                    ))
                    
                    # Ajouter l'historique des opérations
                    for operation in compte.historique:
                        cursor.execute("""
                            INSERT INTO operations (code_cpt, date_operation, type_operation, 
                                                  montant, solde_apres, description)
                            VALUES (%s, %s, %s, %s, %s, %s)
                        """, (
                            compte.code_cpt, operation['date'], operation['type'],
                            operation['montant'], operation['solde_apres'], operation['description']
                        ))
                    
                    conn.commit()
                    return True
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout du compte: {e}")
            return False
    
    def modifier_compte(self, compte: Compte) -> bool:
        """
        Modifie un compte dans la base de données.
        
        Args:
            compte (Compte): Compte modifié
            
        Returns:
            bool: True si la modification réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        UPDATE comptes 
                        SET solde=%s, actif=%s
                        WHERE code_cpt=%s
                    """, (compte.solde, compte.actif, compte.code_cpt))
                    conn.commit()
                    return cursor.rowcount > 0
        except Exception as e:
            self.logger.error(f"Erreur lors de la modification du compte: {e}")
            return False
    
    def ajouter_operation(self, code_cpt: int, type_operation: str, 
                         montant: Decimal, solde_apres: Decimal, description: str) -> bool:
        """
        Ajoute une opération à l'historique.
        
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
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO operations (code_cpt, type_operation, montant, solde_apres, description)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (code_cpt, type_operation, montant, solde_apres, description))
                    conn.commit()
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
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cursor:
                    # Récupérer le compte
                    cursor.execute("""
                        SELECT * FROM comptes WHERE code_cpt=%s
                    """, (code_cpt,))
                    row = cursor.fetchone()
                    
                    if not row:
                        return None
                    
                    # Créer l'objet compte
                    compte = Compte.__new__(Compte)
                    compte.code_cpt = row['code_cpt']
                    compte.code_cli = row['code_cli']
                    compte.d_cpt = row['d_cpt']
                    compte.solde = row['solde']
                    compte.actif = row['actif']
                    
                    # Récupérer l'historique des opérations
                    cursor.execute("""
                        SELECT * FROM operations 
                        WHERE code_cpt=%s 
                        ORDER BY date_operation DESC
                    """, (code_cpt,))
                    
                    compte.historique = []
                    for op_row in cursor.fetchall():
                        operation = {
                            'date': op_row['date_operation'],
                            'type': op_row['type_operation'],
                            'montant': op_row['montant'],
                            'solde_apres': op_row['solde_apres'],
                            'description': op_row['description']
                        }
                        compte.historique.append(operation)
                    
                    return compte
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération du compte: {e}")
            return None
    
    def lister_comptes(self, code_cli: Optional[int] = None) -> List[Compte]:
        """
        Récupère tous les comptes ou ceux d'un client spécifique.
        
        Args:
            code_cli (int, optional): Code du client pour filtrer
            
        Returns:
            List[Compte]: Liste des comptes
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cursor:
                    if code_cli:
                        cursor.execute("""
                            SELECT * FROM comptes WHERE code_cli=%s ORDER BY d_cpt DESC
                        """, (code_cli,))
                    else:
                        cursor.execute("""
                            SELECT * FROM comptes ORDER BY d_cpt DESC
                        """)
                    
                    comptes = []
                    for row in cursor.fetchall():
                        compte = Compte.__new__(Compte)
                        compte.code_cpt = row['code_cpt']
                        compte.code_cli = row['code_cli']
                        compte.d_cpt = row['d_cpt']
                        compte.solde = row['solde']
                        compte.actif = row['actif']
                        compte.historique = []  # On peut charger l'historique séparément si nécessaire
                        comptes.append(compte)
                    
                    return comptes
                    
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des comptes: {e}")
            return []
    
    def test_connection(self) -> bool:
        """
        Teste la connexion à la base de données.
        
        Returns:
            bool: True si la connexion réussit
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    return True
        except Exception as e:
            self.logger.error(f"Erreur de connexion: {e}")
            return False