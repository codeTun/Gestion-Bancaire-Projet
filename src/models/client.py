from datetime import datetime
from typing import Optional, Dict, Any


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
    
    def valider_telephone(self, telephone: str) -> bool:
        if not telephone:
            return True
        
        telephone = telephone.strip()
        if len(telephone) < 8:
            return False
        
        if telephone.startswith('216'):
            return len(telephone) == 11 and telephone.isdigit()
        elif telephone.startswith('+216'):
            return len(telephone) == 12 and telephone[1:].isdigit()
        else:
            return len(telephone) >= 8 and telephone.isdigit()
    
    def valider_email(self, email: str) -> bool:
        if not email:
            return True
        
        email = email.strip().lower()
        if '@' not in email or '.' not in email:
            return False
        
        parties = email.split('@')
        if len(parties) != 2:
            return False
        
        nom_utilisateur, domaine = parties
        if len(nom_utilisateur) < 1 or len(domaine) < 3:
            return False
        
        return True
    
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
    
    def nom_complet(self) -> str:
        return f"{self.nom} {self.prenom}"
    
    def __str__(self) -> str:
        return f"Client {self.code_cli}: {self.nom_complet()}"
    
    def __repr__(self) -> str:
        return f"Client(code_cli={self.code_cli}, nom='{self.nom}', prenom='{self.prenom}')"