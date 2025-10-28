from typing import List, Dict, Any, Optional
import logging
from datetime import datetime, timedelta
from decimal import Decimal

try:
    from models.compte import Compte
except ImportError:
    from ..models.compte import Compte


class OperationController:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
    
    def obtenir_operations_recentes(self, limite: int = 50) -> List[Dict[str, Any]]:
        # Récupère les opérations les plus récentes de tous les comptes
        toutes_operations = []
        
        comptes = self.db_manager.lister_tous_comptes()
        for compte in comptes:
            for operation in compte.historique:
                op_avec_info = {
                    'code_cpt': compte.code_cpt,
                    'code_cli': compte.code_cli,
                    'date': operation['date'],
                    'type': operation['type'],
                    'montant': operation['montant'],
                    'description': operation['description'],
                    'nouveau_solde': operation['nouveau_solde']
                }
                toutes_operations.append(op_avec_info)
        
        # Tri par date décroissante
        toutes_operations.sort(key=lambda x: x['date'], reverse=True)
        
        return toutes_operations[:limite]
    
    def obtenir_operations_compte(self, code_cpt: int, limite: int = 20) -> List[Dict[str, Any]]:
        compte = self.db_manager.obtenir_compte(code_cpt)
        if not compte:
            return []
        
        operations = compte.obtenir_historique_limite(limite)
        
        # Ajouter les infos du compte à chaque opération
        for op in operations:
            op['code_cpt'] = code_cpt
            op['code_cli'] = compte.code_cli
        
        return operations
    
    def obtenir_operations_client(self, code_cli: int, limite: int = 50) -> List[Dict[str, Any]]:
        # Récupère toutes les opérations d'un client sur tous ses comptes
        operations_client = []
        
        comptes = self.db_manager.obtenir_comptes_client(code_cli)
        for compte in comptes:
            for operation in compte.historique:
                op_avec_info = {
                    'code_cpt': compte.code_cpt,
                    'code_cli': code_cli,
                    'date': operation['date'],
                    'type': operation['type'],
                    'montant': operation['montant'],
                    'description': operation['description'],
                    'nouveau_solde': operation['nouveau_solde']
                }
                operations_client.append(op_avec_info)
        
        # Tri par date décroissante
        operations_client.sort(key=lambda x: x['date'], reverse=True)
        
        return operations_client[:limite]
    
    def obtenir_operations_par_periode(self, date_debut: datetime, date_fin: datetime) -> List[Dict[str, Any]]:
        # Récupère les opérations dans une période donnée
        operations_periode = []
        
        comptes = self.db_manager.lister_tous_comptes()
        for compte in comptes:
            for operation in compte.historique:
                date_op = operation['date']
                if date_debut <= date_op <= date_fin:
                    op_avec_info = {
                        'code_cpt': compte.code_cpt,
                        'code_cli': compte.code_cli,
                        'date': date_op,
                        'type': operation['type'],
                        'montant': operation['montant'],
                        'description': operation['description'],
                        'nouveau_solde': operation['nouveau_solde']
                    }
                    operations_periode.append(op_avec_info)
        
        # Tri par date
        operations_periode.sort(key=lambda x: x['date'])
        
        return operations_periode
    
    def obtenir_operations_par_type(self, type_operation: str, limite: int = 100) -> List[Dict[str, Any]]:
        # Récupère les opérations d'un type spécifique (versement/retrait)
        operations_type = []
        
        comptes = self.db_manager.lister_tous_comptes()
        for compte in comptes:
            for operation in compte.historique:
                if operation['type'] == type_operation:
                    op_avec_info = {
                        'code_cpt': compte.code_cpt,
                        'code_cli': compte.code_cli,
                        'date': operation['date'],
                        'type': operation['type'],
                        'montant': operation['montant'],
                        'description': operation['description'],
                        'nouveau_solde': operation['nouveau_solde']
                    }
                    operations_type.append(op_avec_info)
        
        # Tri par date décroissante
        operations_type.sort(key=lambda x: x['date'], reverse=True)
        
        return operations_type[:limite]
    
    def calculer_statistiques_operations(self) -> Dict[str, Any]:
        # Calcule des statistiques globales sur les opérations
        operations = self.obtenir_operations_recentes(10000)  # Toutes les opérations
        
        if not operations:
            return {
                'total_operations': 0,
                'total_versements': 0,
                'total_retraits': 0,
                'montant_total_verse': Decimal('0'),
                'montant_total_retire': Decimal('0'),
                'moyenne_versement': Decimal('0'),
                'moyenne_retrait': Decimal('0')
            }
        
        # Séparation par type
        versements = [op for op in operations if op['type'] == 'versement']
        retraits = [op for op in operations if op['type'] == 'retrait']
        
        # Calculs
        montant_total_verse = sum(op['montant'] for op in versements)
        montant_total_retire = sum(op['montant'] for op in retraits)
        
        moyenne_versement = montant_total_verse / len(versements) if versements else Decimal('0')
        moyenne_retrait = montant_total_retire / len(retraits) if retraits else Decimal('0')
        
        return {
            'total_operations': len(operations),
            'total_versements': len(versements),
            'total_retraits': len(retraits),
            'montant_total_verse': montant_total_verse,
            'montant_total_retire': montant_total_retire,
            'moyenne_versement': moyenne_versement,
            'moyenne_retrait': moyenne_retrait,
            'date_calcul': datetime.now().strftime("%d/%m/%Y %H:%M")
        }
    
    def obtenir_activite_quotidienne(self, nb_jours: int = 7) -> Dict[str, Any]:
        # Analyse de l'activité des derniers jours
        date_fin = datetime.now()
        date_debut = date_fin - timedelta(days=nb_jours)
        
        operations = self.obtenir_operations_par_periode(date_debut, date_fin)
        
        # Groupement par jour
        activite_par_jour = {}
        for op in operations:
            date_str = op['date'].strftime("%Y-%m-%d")
            if date_str not in activite_par_jour:
                activite_par_jour[date_str] = {
                    'nb_operations': 0,
                    'nb_versements': 0,
                    'nb_retraits': 0,
                    'montant_verse': Decimal('0'),
                    'montant_retire': Decimal('0')
                }
            
            jour_stats = activite_par_jour[date_str]
            jour_stats['nb_operations'] += 1
            
            if op['type'] == 'versement':
                jour_stats['nb_versements'] += 1
                jour_stats['montant_verse'] += op['montant']
            else:
                jour_stats['nb_retraits'] += 1
                jour_stats['montant_retire'] += op['montant']
        
        return {
            'periode': f"{date_debut.strftime('%d/%m/%Y')} - {date_fin.strftime('%d/%m/%Y')}",
            'activite_par_jour': activite_par_jour,
            'total_operations_periode': len(operations)
        }
    
    def rechercher_operations(self, terme_recherche: str, limite: int = 50) -> List[Dict[str, Any]]:
        # Recherche dans les descriptions d'opérations
        if not terme_recherche or len(terme_recherche) < 2:
            return self.obtenir_operations_recentes(limite)
        
        terme_lower = terme_recherche.lower()
        operations_trouvees = []
        
        comptes = self.db_manager.lister_tous_comptes()
        for compte in comptes:
            for operation in compte.historique:
                # Recherche dans la description
                if terme_lower in operation['description'].lower():
                    op_avec_info = {
                        'code_cpt': compte.code_cpt,
                        'code_cli': compte.code_cli,
                        'date': operation['date'],
                        'type': operation['type'],
                        'montant': operation['montant'],
                        'description': operation['description'],
                        'nouveau_solde': operation['nouveau_solde']
                    }
                    operations_trouvees.append(op_avec_info)
        
        # Tri par date décroissante
        operations_trouvees.sort(key=lambda x: x['date'], reverse=True)
        
        return operations_trouvees[:limite]
    
    def exporter_operations(self, format_export: str = "dict") -> Any:
        # Exporte toutes les opérations dans le format demandé
        operations = self.obtenir_operations_recentes(10000)
        
        if format_export == "dict":
            return operations
        elif format_export == "csv_data":
            # Retourne les données pour un export CSV
            donnees_csv = []
            for op in operations:
                ligne = {
                    'Date': op['date'].strftime("%d/%m/%Y %H:%M"),
                    'Compte': op['code_cpt'],
                    'Client': op['code_cli'],
                    'Type': op['type'],
                    'Montant': str(op['montant']),
                    'Description': op['description'],
                    'Nouveau_Solde': str(op['nouveau_solde'])
                }
                donnees_csv.append(ligne)
            return donnees_csv
        
        return operations
    
    def verifier_coherence_operations(self) -> Dict[str, Any]:
        # Vérification de la cohérence des données d'opérations
        problemes = []
        comptes_verifies = 0
        
        comptes = self.db_manager.lister_tous_comptes()
        for compte in comptes:
            comptes_verifies += 1
            
            # Vérifier que le solde correspond aux opérations
            solde_calcule = Compte.SOLDE_MINIMUM  # Solde initial
            
            for operation in compte.historique:
                if operation['type'] == 'versement':
                    solde_calcule += operation['montant']
                elif operation['type'] == 'retrait':
                    solde_calcule -= operation['montant']
            
            # Tolérance pour les erreurs d'arrondi
            difference = abs(solde_calcule - compte.solde)
            if difference > Decimal('0.001'):
                problemes.append({
                    'compte': compte.code_cpt,
                    'probleme': 'Solde incohérent',
                    'solde_reel': compte.solde,
                    'solde_calcule': solde_calcule,
                    'difference': difference
                })
        
        return {
            'comptes_verifies': comptes_verifies,
            'problemes_detectes': len(problemes),
            'problemes': problemes,
            'verification_ok': len(problemes) == 0
        }