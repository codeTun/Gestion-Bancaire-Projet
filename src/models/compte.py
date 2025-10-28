from datetime import datetime
from typing import Optional, Dict, Any, List
from decimal import Decimal, ROUND_HALF_UP


class Compte:
    # Règles métier bancaires
    SOLDE_MINIMUM = Decimal('250.000')  # 250 DT minimum
    RETRAIT_MAXIMUM = Decimal('500.000')  # 500 DT max par retrait
    
    def __init__(self, code_cpt: int, code_cli: int, solde_initial: Decimal = None):
        self.code_cpt = code_cpt
        self.code_cli = code_cli
        self.d_cpt = datetime.now()
        self.solde = solde_initial or self.SOLDE_MINIMUM
        self.historique = []
        self.actif = True
        
        # Validation du solde initial
        if self.solde < self.SOLDE_MINIMUM:
            raise ValueError(f"Solde initial insuffisant. Minimum requis: {self.SOLDE_MINIMUM}")
    
    def effectuer_versement(self, montant: Decimal, description: str = "") -> bool:
        # Validation du montant
        if montant <= 0:
            return False
        
        # Arrondir le montant à 3 décimales
        montant = montant.quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)
        
        # Mise à jour du solde
        ancien_solde = self.solde
        self.solde += montant
        
        # Enregistrement dans l'historique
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
        # Validation du montant
        if montant <= 0:
            return False
        
        # Vérification du plafond de retrait
        if montant > self.RETRAIT_MAXIMUM:
            return False
        
        # Arrondir le montant
        montant = montant.quantize(Decimal('0.001'), rounding=ROUND_HALF_UP)
        
        # Vérification du solde suffisant
        if (self.solde - montant) < self.SOLDE_MINIMUM:
            return False
        
        # Mise à jour du solde
        ancien_solde = self.solde
        self.solde -= montant
        
        # Enregistrement dans l'historique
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
    
    def obtenir_derniere_operation(self) -> Optional[Dict]:
        if not self.historique:
            return None
        return self.historique[-1]
    
    def obtenir_historique_limite(self, limite: int = 10) -> List[Dict]:
        # Retourne les dernières opérations
        return self.historique[-limite:] if self.historique else []
    
    def calculer_total_versements(self) -> Decimal:
        total = Decimal('0')
        for op in self.historique:
            if op['type'] == 'versement':
                total += op['montant']
        return total
    
    def calculer_total_retraits(self) -> Decimal:
        total = Decimal('0')
        for op in self.historique:
            if op['type'] == 'retrait':
                total += op['montant']
        return total
    
    def fermer_compte(self) -> bool:
        # Un compte ne peut être fermé que si le solde est à zéro
        if self.solde == Decimal('0'):
            self.actif = False
            return True
        return False
    
    def peut_retirer(self, montant: Decimal) -> tuple[bool, str]:
        # Vérification complète pour un retrait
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
        
        # Reconstruction de l'historique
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
    
    def __str__(self) -> str:
        statut = "Actif" if self.actif else "Fermé"
        return f"Compte {self.code_cpt}: {self.solde} DT ({statut})"
    
    def __repr__(self) -> str:
        return f"Compte(code_cpt={self.code_cpt}, solde={self.solde})"