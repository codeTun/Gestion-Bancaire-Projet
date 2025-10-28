"""
Point d'entrée principal de l'application bancaire.

Ce module lance l'application de gestion bancaire avec
l'interface graphique Tkinter.

Auteur: Étudiant ING2
Date: Octobre 2025
"""

import sys
import os
import logging
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
current_dir = Path(__file__).parent
project_root = current_dir.parent
sys.path.insert(0, str(project_root))

try:
    from views.main_window import MainWindow
except ImportError as e:
    print(f"Erreur d'import: {e}")
    print("Tentative d'import alternatif...")
    try:
        # Essayer l'import depuis le répertoire parent
        sys.path.insert(0, str(project_root))
        from src.views.main_window import MainWindow
    except ImportError as e2:
        print(f"Erreur d'import alternatif: {e2}")
        print("Assurez-vous que tous les modules sont présents")
        print("Structure attendue: src/views/main_window.py")
        sys.exit(1)


def setup_logging():
    """Configure le système de logging global."""
    # Créer le dossier de logs s'il n'existe pas
    log_dir = project_root / "logs"
    log_dir.mkdir(exist_ok=True)
    
    # Configuration du logging
    log_file = log_dir / "banque.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Logger spécifique pour l'application
    logger = logging.getLogger('banque_app')
    logger.info("=" * 50)
    logger.info("Démarrage de l'application bancaire")
    logger.info("=" * 50)
    
    return logger


def check_dependencies():
    """Vérifie les dépendances requises."""
    required_modules = ['tkinter', 'decimal', 'datetime', 'typing']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        print(f"Modules manquants: {', '.join(missing_modules)}")
        return False
    
    return True


def main():
    """Fonction principale de l'application."""
    print("🏦 Système de Gestion Bancaire")
    print("=" * 40)
    print("Chargement en cours...")
    
    # Vérifier les dépendances
    if not check_dependencies():
        print("❌ Dépendances manquantes. Impossible de démarrer l'application.")
        return 1
    
    # Configurer le logging
    logger = setup_logging()
    
    try:
        # Créer et lancer l'application
        logger.info("Initialisation de l'interface graphique")
        app = MainWindow()
        
        logger.info("Lancement de l'application")
        print("✅ Application démarrée avec succès!")
        print("📋 Consultez le fichier logs/banque.log pour les détails")
        
        # Lancer la boucle principale
        app.run()
        
    except KeyboardInterrupt:
        logger.info("Application interrompue par l'utilisateur")
        print("\n⚠️  Application interrompue par l'utilisateur")
        return 0
        
    except Exception as e:
        logger.error(f"Erreur fatale: {e}", exc_info=True)
        print(f"❌ Erreur fatale: {e}")
        print("📋 Consultez le fichier logs/banque.log pour plus de détails")
        return 1
    
    finally:
        logger.info("Arrêt de l'application")
        print("👋 Au revoir!")
    
    return 0


if __name__ == "__main__":
    # Point d'entrée de l'application
    exit_code = main()
    sys.exit(exit_code)