import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal

try:
    from models.client import Client
    from models.compte import Compte
except ImportError:
    from ..models.client import Client
    from ..models.compte import Compte


class MockDatabaseManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.clients_file = os.path.join(data_dir, "clients.json")
        self.comptes_file = os.path.join(data_dir, "comptes.json")
        
        # Créer le dossier data s'il n'existe pas
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # Initialiser les fichiers s'ils n'existent pas
        self._init_files()
        
        # Cache en mémoire pour les performances
        self._clients_cache = {}
        self._comptes_cache = {}
        self._charger_donnees()
    
    def _init_files(self):
        # Créer les fichiers JSON vides si ils n'existent pas
        if not os.path.exists(self.clients_file):
            with open(self.clients_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.comptes_file):
            with open(self.comptes_file, 'w', encoding='utf-8') as f:
                json.dump({}, f)
    
    def _charger_donnees(self):
        # Chargement des clients
        try:
            with open(self.clients_file, 'r', encoding='utf-8') as f:
                clients_data = json.load(f)
                self._clients_cache = {}
                for code_str, client_data in clients_data.items():
                    client = Client.from_dict(client_data)
                    self._clients_cache[int(code_str)] = client
        except (FileNotFoundError, json.JSONDecodeError):
            self._clients_cache = {}
        
        # Chargement des comptes
        try:
            with open(self.comptes_file, 'r', encoding='utf-8') as f:
                comptes_data = json.load(f)
                self._comptes_cache = {}
                for code_str, compte_data in comptes_data.items():
                    compte = Compte.from_dict(compte_data)
                    self._comptes_cache[int(code_str)] = compte
        except (FileNotFoundError, json.JSONDecodeError):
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
    
    # Méthodes pour les clients
    def client_existe(self, code_cli: int) -> bool:
        return code_cli in self._clients_cache
    
    def sauvegarder_client(self, client: Client) -> bool:
        try:
            self._clients_cache[client.code_cli] = client
            self._sauvegarder_clients()
            return True
        except Exception:
            return False
    
    def obtenir_client(self, code_cli: int) -> Optional[Client]:
        return self._clients_cache.get(code_cli)
    
    def modifier_client(self, client: Client) -> bool:
        if client.code_cli in self._clients_cache:
            self._clients_cache[client.code_cli] = client
            self._sauvegarder_clients()
            return True
        return False
    
    def supprimer_client(self, code_cli: int) -> bool:
        if code_cli in self._clients_cache:
            del self._clients_cache[code_cli]
            self._sauvegarder_clients()
            return True
        return False
    
    def lister_tous_clients(self) -> List[Client]:
        return list(self._clients_cache.values())
    
    # Méthodes pour les comptes
    def compte_existe(self, code_cpt: int) -> bool:
        return code_cpt in self._comptes_cache
    
    def sauvegarder_compte(self, compte: Compte) -> bool:
        try:
            self._comptes_cache[compte.code_cpt] = compte
            self._sauvegarder_comptes()
            return True
        except Exception:
            return False
    
    def obtenir_compte(self, code_cpt: int) -> Optional[Compte]:
        return self._comptes_cache.get(code_cpt)
    
    def modifier_compte(self, compte: Compte) -> bool:
        if compte.code_cpt in self._comptes_cache:
            self._comptes_cache[compte.code_cpt] = compte
            self._sauvegarder_comptes()
            return True
        return False
    
    def supprimer_compte(self, code_cpt: int) -> bool:
        if code_cpt in self._comptes_cache:
            del self._comptes_cache[code_cpt]
            self._sauvegarder_comptes()
            return True
        return False
    
    def lister_tous_comptes(self) -> List[Compte]:
        return list(self._comptes_cache.values())
    
    def obtenir_comptes_client(self, code_cli: int) -> List[Compte]:
        comptes_client = []
        for compte in self._comptes_cache.values():
            if compte.code_cli == code_cli and compte.actif:
                comptes_client.append(compte)
        return comptes_client
    
    def rechercher_comptes_par_client(self, terme_recherche: str) -> List[tuple[Compte, str]]:
        # Retourne une liste de tuples (compte, nom_client)
        resultats = []
        terme_lower = terme_recherche.lower()
        
        for compte in self._comptes_cache.values():
            client = self._clients_cache.get(compte.code_cli)
            if client:
                nom_complet = client.nom_complet().lower()
                if (terme_lower in nom_complet or 
                    terme_lower in str(compte.code_cpt) or
                    terme_lower in str(compte.code_cli)):
                    resultats.append((compte, client.nom_complet()))
        
        return resultats
    
    # Méthodes utilitaires
    def obtenir_statistiques_globales(self) -> Dict[str, Any]:
        total_clients = len(self._clients_cache)
        total_comptes = len(self._comptes_cache)
        comptes_actifs = sum(1 for c in self._comptes_cache.values() if c.actif)
        
        # Calcul du solde total
        solde_total = Decimal('0')
        for compte in self._comptes_cache.values():
            if compte.actif:
                solde_total += compte.solde
        
        return {
            'total_clients': total_clients,
            'total_comptes': total_comptes,
            'comptes_actifs': comptes_actifs,
            'comptes_fermes': total_comptes - comptes_actifs,
            'solde_total_banque': solde_total,
            'date_maj': datetime.now().isoformat()
        }
    
    def sauvegarder_tout(self):
        # Force la sauvegarde de toutes les données
        self._sauvegarder_clients()
        self._sauvegarder_comptes()
    
    def recharger_donnees(self):
        # Recharge les données depuis les fichiers
        self._charger_donnees()
    
    # Méthodes de compatibilité pour d'autres parties du code
    def connect(self):
        # Simulation de connexion
        pass
    
    def disconnect(self):
        # Simulation de déconnexion
        self.sauvegarder_tout()