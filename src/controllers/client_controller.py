from typing import List, Optional, Dict, Any
import logging

try:
    from models.client import Client
    from utils.validators import valider_nom, valider_code_client, valider_telephone, valider_email
except ImportError:
    # Fallback pour les imports relatifs
    from ..models.client import Client
    from ..utils.validators import valider_nom, valider_code_client, valider_telephone, valider_email


class ClientController:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
    
    def ajouter_client(self, code_cli: int, nom: str, prenom: str, 
                      telephone: str = None, email: str = None, adresse: str = None) -> tuple[bool, str]:
        # Nettoyage des données
        nom = nom.strip().title()
        prenom = prenom.strip().title()
        
        # Validation des données obligatoires
        if not nom or not prenom:
            return False, "Nom et prénom obligatoires"
        
        if len(nom) < 2 or len(prenom) < 2:
            return False, "Nom et prénom doivent contenir au moins 2 caractères"
        
        # Vérification unicité du code client
        if self.db_manager.client_existe(code_cli):
            return False, f"Client {code_cli} existe déjà"
        
        # Validation du téléphone si fourni
        if telephone:
            telephone = telephone.strip()
            if not self._valider_telephone_tunisien(telephone):
                return False, "Format téléphone invalide"
        
        # Validation email si fourni
        if email:
            email = email.strip().lower()
            if not self._valider_email_simple(email):
                return False, "Format email invalide"
        
        try:
            # Création du client
            nouveau_client = Client(code_cli, nom, prenom, telephone, email, adresse)
            
            # Sauvegarde en base
            if self.db_manager.sauvegarder_client(nouveau_client):
                self.logger.info(f"Client {code_cli} créé: {nom} {prenom}")
                return True, f"Client {nom} {prenom} créé avec succès"
            else:
                return False, "Erreur lors de la sauvegarde"
                
        except Exception as e:
            self.logger.error(f"Erreur création client: {e}")
            return False, "Erreur inattendue lors de la création"
    
    def modifier_client(self, code_cli: int, nom: str = None, prenom: str = None,
                       telephone: str = None, email: str = None, adresse: str = None) -> tuple[bool, str]:
        # Récupération du client existant
        client = self.db_manager.obtenir_client(code_cli)
        if not client:
            return False, "Client introuvable"
        
        # Mise à jour des champs modifiés
        if nom:
            client.nom = nom.strip().title()
        if prenom:
            client.prenom = prenom.strip().title()
        if telephone is not None:
            if telephone and not self._valider_telephone_tunisien(telephone):
                return False, "Format téléphone invalide"
            client.telephone = telephone.strip() if telephone else None
        if email is not None:
            if email and not self._valider_email_simple(email):
                return False, "Format email invalide"
            client.email = email.strip().lower() if email else None
        if adresse is not None:
            client.adresse = adresse.strip() if adresse else None
        
        try:
            if self.db_manager.modifier_client(client):
                return True, "Client modifié avec succès"
            else:
                return False, "Erreur lors de la modification"
        except Exception as e:
            self.logger.error(f"Erreur modification client {code_cli}: {e}")
            return False, "Erreur inattendue"
    
    def supprimer_client(self, code_cli: int) -> tuple[bool, str]:
        # Vérifier que le client existe
        client = self.db_manager.obtenir_client(code_cli)
        if not client:
            return False, "Client introuvable"
        
        # Vérifier qu'il n'a pas de comptes actifs
        comptes_actifs = self.db_manager.obtenir_comptes_client(code_cli)
        if comptes_actifs:
            return False, "Impossible de supprimer: client possède des comptes actifs"
        
        try:
            if self.db_manager.supprimer_client(code_cli):
                self.logger.info(f"Client {code_cli} supprimé")
                return True, "Client supprimé avec succès"
            else:
                return False, "Erreur lors de la suppression"
        except Exception as e:
            self.logger.error(f"Erreur suppression client {code_cli}: {e}")
            return False, "Erreur inattendue"
    
    def obtenir_client(self, code_cli: int) -> Optional[Client]:
        return self.db_manager.obtenir_client(code_cli)
    
    def lister_clients(self, tri_par_nom: bool = True) -> List[Client]:
        clients = self.db_manager.lister_tous_clients()
        
        if tri_par_nom:
            # Tri par nom puis prénom
            clients.sort(key=lambda c: (c.nom, c.prenom))
        
        return clients
    
    def rechercher_clients(self, terme_recherche: str) -> List[Client]:
        if not terme_recherche or len(terme_recherche) < 2:
            return []
        
        terme = terme_recherche.lower().strip()
        clients = self.lister_clients()
        
        # Recherche dans nom, prénom et code
        resultats = []
        for client in clients:
            if (terme in client.nom.lower() or 
                terme in client.prenom.lower() or 
                terme in str(client.code_cli)):
                resultats.append(client)
        
        return resultats
    
    def generer_code_client_suivant(self) -> int:
        # Génère le prochain code client disponible
        clients = self.lister_clients()
        if not clients:
            return 1001  # Premier code client
        
        max_code = max(client.code_cli for client in clients)
        return max_code + 1
    
    def obtenir_statistiques(self) -> Dict[str, Any]:
        clients = self.lister_clients()
        
        stats = {
            'total_clients': len(clients),
            'clients_avec_telephone': sum(1 for c in clients if c.telephone),
            'clients_avec_email': sum(1 for c in clients if c.email),
            'dernier_client_cree': None
        }
        
        if clients:
            # Client le plus récemment créé
            dernier = max(clients, key=lambda c: c.date_creation)
            stats['dernier_client_cree'] = {
                'code': dernier.code_cli,
                'nom': dernier.nom_complet(),
                'date': dernier.date_creation.strftime("%d/%m/%Y")
            }
        
        return stats
    
    def _valider_telephone_tunisien(self, telephone: str) -> bool:
        # Validation spécifique pour les numéros tunisiens
        if not telephone:
            return True
        
        # Nettoyage du numéro
        tel_clean = ''.join(c for c in telephone if c.isdigit() or c == '+')
        
        # Formats acceptés:
        # +21612345678 (12 caractères)
        # 21612345678 (11 caractères) 
        # 12345678 (8 caractères minimum)
        
        if tel_clean.startswith('+216'):
            return len(tel_clean) == 12 and tel_clean[1:].isdigit()
        elif tel_clean.startswith('216'):
            return len(tel_clean) == 11 and tel_clean.isdigit()
        else:
            return len(tel_clean) >= 8 and tel_clean.isdigit()
    
    def _valider_email_simple(self, email: str) -> bool:
        # Validation email basique mais efficace
        if not email:
            return True
        
        # Doit contenir @ et .
        if '@' not in email or '.' not in email:
            return False
        
        # Séparer nom d'utilisateur et domaine
        parties = email.split('@')
        if len(parties) != 2:
            return False
        
        nom_utilisateur, domaine = parties
        
        # Vérifications basiques
        if len(nom_utilisateur) < 1 or len(domaine) < 3:
            return False
        
        if domaine.count('.') < 1:
            return False
        
        # Caractères interdits
        caracteres_interdits = [' ', '..', '@@', '--']
        for interdit in caracteres_interdits:
            if interdit in email:
                return False
        
        return True