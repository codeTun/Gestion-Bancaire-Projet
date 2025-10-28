# Système de Gestion Bancaire

Application complète de gestion bancaire développée en Python avec interface graphique Tkinter.

## Fonctionnalités

### Gestion des Clients

- Création, modification et suppression de clients
- Validation des données (téléphone, email)
- Recherche et tri des clients
- Historique des clients

### Gestion des Comptes

- Ouverture de comptes bancaires
- Suivi des soldes en temps réel
- Fermeture de comptes
- Association clients-comptes

### Opérations Bancaires

- Versements d'argent
- Retraits avec contrôles (max 500 DT)
- Historique complet des transactions
- Statistiques détaillées

### Règles Métier

- Solde minimum obligatoire : 250 DT
- Retrait maximum : 500 DT par opération
- Validation automatique des montants
- Sauvegarde permanente des données

## Architecture Technique

- **Modèles** : Classes Client et Compte avec logique métier
- **Contrôleurs** : Logique applicative séparée
- **Vues** : Interface graphique modulaire
- **Persistance** : Stockage JSON avec cache mémoire

## Installation et Utilisation

### Prérequis

- Python 3.7 ou supérieur
- Tkinter (inclus avec Python)

### Lancement

```bash
python main.py
```

## Structure du Projet

- `src/models/` : Classes métier (Client, Compte)
- `src/controllers/` : Logique applicative
- `src/views/` : Interface graphique
- `src/utils/` : Utilitaires et validation
- `data/` : Stockage des données JSON

## Données de Démonstration

L'application se lance avec des données d'exemple :

- 4 clients préconfigurés
- 5 comptes bancaires
- Historique d'opérations

Toutes les données sont sauvegardées automatiquement.

## Développement

Projet réalisé dans le cadre du cours de Programmation Python - ING2.
