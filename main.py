import sys
import os
from pathlib import Path

# Configuration du chemin pour importer les modules
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

def main():
    print("Système de Gestion Bancaire")
    print("=" * 40)
    
    # Vérification des dépendances PostgreSQL
    try:
        import psycopg2
        postgres_ok = True
        print("PostgreSQL detecté")
    except ImportError:
        postgres_ok = False
        print("PostgreSQL non installé - utilisation base locale")
    
    try:
        # Import des modules principaux
        from utils.mock_database_manager import MockDatabaseManager
        from controllers.client_controller import ClientController
        from controllers.compte_controller import CompteController
        from controllers.operation_controller import OperationController
        from views.main_window import MainWindow
        
        # Initialisation de la base de données en mémoire
        db_manager = MockDatabaseManager()
        
        # Création des contrôleurs
        client_ctrl = ClientController(db_manager)
        compte_ctrl = CompteController(db_manager)
        operation_ctrl = OperationController(db_manager)
        
        print("Chargement de l'interface graphique...")
        
        # Lancement de l'application GUI
        app = MainWindow(db_manager, client_ctrl, compte_ctrl, operation_ctrl)
        app.run()
        
    except ImportError as e:
        print(f"Erreur module manquant: {e}")
        print("Vérifiez l'installation des modules requis")
        
    except Exception as e:
        print(f"Erreur inattendue: {e}")
        
    input("Appuyez sur Entrée pour quitter...")

if __name__ == "__main__":
    main()