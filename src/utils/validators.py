import re
from typing import Any


def valider_nom(nom: str) -> bool:
    """Valide un nom ou prénom"""
    if not nom or len(nom.strip()) < 2:
        return False
    
    # Autoriser lettres, espaces, tirets et apostrophes
    pattern = r"^[a-zA-ZÀ-ÿ\s\-']+$"
    return bool(re.match(pattern, nom.strip()))


def valider_code_client(code: int) -> bool:
    """Valide un code client"""
    return isinstance(code, int) and 1000 <= code <= 99999


def valider_telephone(telephone: str) -> bool:
    """Valide un numéro de téléphone tunisien"""
    if not telephone:
        return True  # Optionnel
    
    # Nettoyage
    tel_clean = ''.join(c for c in telephone if c.isdigit() or c == '+')
    
    # Formats acceptés
    if tel_clean.startswith('+216'):
        return len(tel_clean) == 12 and tel_clean[1:].isdigit()
    elif tel_clean.startswith('216'):
        return len(tel_clean) == 11 and tel_clean.isdigit()
    else:
        return len(tel_clean) >= 8 and tel_clean.isdigit()


def valider_email(email: str) -> bool:
    """Valide une adresse email"""
    if not email:
        return True  # Optionnel
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))


def nettoyer_chaine(chaine: str) -> str:
    """Nettoie une chaîne de caractères"""
    if not chaine:
        return ""
    
    return chaine.strip().title()


class ValidationError(Exception):
    """Exception pour les erreurs de validation"""
    pass