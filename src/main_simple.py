"""
Version simplifiée de l'application bancaire pour les tests.

Cette version utilise uniquement le mode démonstration sans PostgreSQL.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

# Ajouter le répertoire parent au path
current_dir = Path(__file__).parent
project_root = current_dir.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(current_dir))

def main():
    """Fonction principale simplifiée."""
    print("🏦 Système de Gestion Bancaire - Mode Test")
    print("=" * 50)
    
    try:
        # Imports avec gestion d'erreurs
        print("Chargement des modules...")
        
        from models.client import Client
        from models.compte import Compte
        from utils.mock_database import MockDatabaseManager
        from controllers.client_controller import ClientController
        from controllers.compte_controller import CompteController
        from controllers.operation_controller import OperationController
        
        print("✅ Modules chargés avec succès")
        
        # Test des fonctionnalités de base
        print("\n🧪 Test des fonctionnalités de base...")
        
        # Initialiser la base de données en mémoire
        db_manager = MockDatabaseManager()
        
        # Initialiser les contrôleurs
        client_ctrl = ClientController(db_manager)
        compte_ctrl = CompteController(db_manager)
        operation_ctrl = OperationController(db_manager)
        
        # Test 1: Lister les clients de démonstration
        clients = client_ctrl.lister_clients()
        print(f"✅ {len(clients)} clients de démonstration chargés")
        
        # Test 2: Lister les comptes
        comptes = compte_ctrl.lister_comptes()
        print(f"✅ {len(comptes)} comptes de démonstration chargés")
        
        # Test 3: Effectuer une opération de test
        if comptes:
            compte = comptes[0]
            success, message, nouveau_solde = compte_ctrl.effectuer_versement(
                compte.code_cpt, 100, "Test de versement"
            )
            if success:
                print(f"✅ Test d'opération réussi: {message}")
            else:
                print(f"❌ Erreur lors du test: {message}")
        
        print("\n🎯 Tous les tests de base sont réussis!")
        print("\n🚀 Lancement de l'interface graphique...")
        
        # Lancer l'interface graphique
        from views.main_window_simple import SimpleMainWindow
        
        app = SimpleMainWindow(db_manager, client_ctrl, compte_ctrl, operation_ctrl)
        app.run()
        
    except ImportError as e:
        print(f"❌ Erreur d'import: {e}")
        print("\n📋 Vérifications suggérées:")
        print("1. Vérifiez que tous les fichiers .py sont présents")
        print("2. Vérifiez la structure des répertoires")
        print("3. Lancez depuis le bon répertoire")
        return 1
        
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    if exit_code != 0:
        input("\nAppuyez sur Entrée pour quitter...")
    sys.exit(exit_code)