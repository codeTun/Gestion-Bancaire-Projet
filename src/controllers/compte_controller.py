from typing import List, Optional, Dict, Any, Tuple
import logging
from decimal import Decimal

try:
    from models.compte import Compte
    from models.client import Client
except ImportError:
    from ..models.compte import Compte
    from ..models.client import Client


class CompteController:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
    
    def creer_compte(self, code_cpt: int, code_cli: int, solde_initial: Decimal = None) -> Tuple[bool, str]:
        # Vérification que le compte n'existe pas déjà
        if self.db_manager.compte_existe(code_cpt):
            return False, f"Le compte {code_cpt} existe déjà"
        
        # Vérification que le client existe
        client = self.db_manager.obtenir_client(code_cli)
        if not client:
            return False, f"Client {code_cli} introuvable"
        
        # Validation du solde initial
        if solde_initial is None:
            solde_initial = Compte.SOLDE_MINIMUM
        
        if solde_initial < Compte.SOLDE_MINIMUM:
            return False, f"Solde initial minimum: {Compte.SOLDE_MINIMUM} DT"
        
        try:
            # Création du compte
            nouveau_compte = Compte(code_cpt, code_cli, solde_initial)
            
            # Sauvegarde en base
            if self.db_manager.sauvegarder_compte(nouveau_compte):
                self.logger.info(f"Compte {code_cpt} créé pour client {code_cli}")
                return True, f"Compte {code_cpt} créé avec succès (solde: {solde_initial} DT)"
            else:
                return False, "Erreur lors de la sauvegarde du compte"
                
        except ValueError as e:
            return False, str(e)
        except Exception as e:
            self.logger.error(f"Erreur création compte {code_cpt}: {e}")
            return False, "Erreur inattendue lors de la création"
    
    def effectuer_versement(self, code_cpt: int, montant: Decimal, description: str = "") -> Tuple[bool, str, Optional[Decimal]]:
        # Récupération du compte
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return False, "Compte introuvable", None
        
        if not compte.actif:
            return False, "Compte fermé", None
        
        # Validation du montant
        if montant <= 0:
            return False, "Montant invalide", None
        
        try:
            # Effectuer le versement
            ancien_solde = compte.solde
            if compte.effectuer_versement(montant, description):
                # Sauvegarder en base
                if self.db_manager.modifier_compte(compte):
                    self.logger.info(f"Versement {montant} DT sur compte {code_cpt}")
                    return True, f"Versement effectué. Nouveau solde: {compte.solde} DT", compte.solde
                else:
                    # Rollback en cas d'erreur de sauvegarde
                    compte.solde = ancien_solde
                    return False, "Erreur lors de la sauvegarde", None
            else:
                return False, "Impossible d'effectuer le versement", None
                
        except Exception as e:
            self.logger.error(f"Erreur versement compte {code_cpt}: {e}")
            return False, "Erreur inattendue", None
    
    def effectuer_retrait(self, code_cpt: int, montant: Decimal, description: str = "") -> Tuple[bool, str, Optional[Decimal]]:
        # Récupération du compte
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return False, "Compte introuvable", None
        
        if not compte.actif:
            return False, "Compte fermé", None
        
        # Vérification des conditions de retrait
        peut_retirer, message = compte.peut_retirer(montant)
        if not peut_retirer:
            return False, message, None
        
        try:
            # Effectuer le retrait
            ancien_solde = compte.solde
            if compte.effectuer_retrait(montant, description):
                # Sauvegarder en base
                if self.db_manager.modifier_compte(compte):
                    self.logger.info(f"Retrait {montant} DT du compte {code_cpt}")
                    return True, f"Retrait effectué. Nouveau solde: {compte.solde} DT", compte.solde
                else:
                    # Rollback en cas d'erreur de sauvegarde
                    compte.solde = ancien_solde
                    return False, "Erreur lors de la sauvegarde", None
            else:
                return False, "Impossible d'effectuer le retrait", None
                
        except Exception as e:
            self.logger.error(f"Erreur retrait compte {code_cpt}: {e}")
            return False, "Erreur inattendue", None
    
    def fermer_compte(self, code_cpt: int) -> Tuple[bool, str]:
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return False, "Compte introuvable"
        
        if not compte.actif:
            return False, "Compte déjà fermé"
        
        # Vérifier que le solde est zéro
        if compte.solde != Decimal('0'):
            return False, f"Impossible de fermer: solde actuel {compte.solde} DT"
        
        try:
            if compte.fermer_compte():
                if self.db_manager.modifier_compte(compte):
                    self.logger.info(f"Compte {code_cpt} fermé")
                    return True, "Compte fermé avec succès"
                else:
                    compte.actif = True  # Rollback
                    return False, "Erreur lors de la sauvegarde"
            else:
                return False, "Impossible de fermer le compte"
                
        except Exception as e:
            self.logger.error(f"Erreur fermeture compte {code_cpt}: {e}")
            return False, "Erreur inattendue"
    
    def obtenir_compte(self, code_cpt: int) -> Optional[Compte]:
        return self.db_manager.obtenir_compte(code_cpt)
    
    def obtenir_compte_avec_client(self, code_cpt: int) -> Tuple[Optional[Compte], Optional[Client]]:
        compte = self.db_manager.obtenir_compte(code_cpt)
        if compte:
            client = self.db_manager.obtenir_client(compte.code_cli)
            return compte, client
        return None, None
    
    def lister_comptes_client(self, code_cli: int) -> List[Compte]:
        return self.db_manager.obtenir_comptes_client(code_cli)
    
    def lister_tous_comptes(self) -> List[Compte]:
        return self.db_manager.lister_tous_comptes()
    
    def rechercher_comptes(self, terme_recherche: str) -> List[Tuple[Compte, str]]:
        # Retourne liste de (compte, nom_client)
        if not terme_recherche or len(terme_recherche) < 1:
            # Si pas de terme, retourner tous les comptes
            comptes = self.lister_tous_comptes()
            resultats = []
            for compte in comptes:
                client = self.db_manager.obtenir_client(compte.code_cli)
                nom_client = client.nom_complet() if client else "Client inconnu"
                resultats.append((compte, nom_client))
            return resultats
        
        return self.db_manager.rechercher_comptes_par_client(terme_recherche)
    
    def generer_code_compte_suivant(self) -> int:
        comptes = self.lister_tous_comptes()
        if not comptes:
            return 5001  # Premier code compte
        
        max_code = max(compte.code_cpt for compte in comptes)
        return max_code + 1
    
    def obtenir_historique_compte(self, code_cpt: int, limite: int = 20) -> List[Dict[str, Any]]:
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return []
        
        return compte.obtenir_historique_limite(limite)
    
    def calculer_statistiques_compte(self, code_cpt: int) -> Dict[str, Any]:
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return {}
        
        stats = {
            'code_compte': code_cpt,
            'solde_actuel': compte.solde,
            'date_ouverture': compte.d_cpt.strftime("%d/%m/%Y"),
            'statut': "Actif" if compte.actif else "Fermé",
            'nb_operations': len(compte.historique),
            'total_versements': compte.calculer_total_versements(),
            'total_retraits': compte.calculer_total_retraits()
        }
        
        # Dernière opération
        derniere_op = compte.obtenir_derniere_operation()
        if derniere_op:
            stats['derniere_operation'] = {
                'date': derniere_op['date'].strftime("%d/%m/%Y %H:%M"),
                'type': derniere_op['type'],
                'montant': derniere_op['montant']
            }
        
        return stats
    
    def valider_operation_possible(self, code_cpt: int, type_operation: str, montant: Decimal) -> Tuple[bool, str]:
        # Pré-validation d'une opération sans l'exécuter
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return False, "Compte introuvable"
        
        if not compte.actif:
            return False, "Compte fermé"
        
        if montant <= 0:
            return False, "Montant invalide"
        
        if type_operation == "retrait":
            return compte.peut_retirer(montant)
        elif type_operation == "versement":
            return True, "Versement autorisé"
        else:
            return False, "Type d'opération invalide"