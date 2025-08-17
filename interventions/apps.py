# ============================================================================
# CONFIGURATION DE L'APPLICATION INTERVENTIONS
# ============================================================================
# Ce fichier configure l'application Django et initialise MongoDB

from django.apps import AppConfig


class InterventionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'interventions'
    verbose_name = 'Gestion des Interventions'

    def ready(self):
        """
        Méthode appelée quand l'application Django est prête
        Initialise MongoDB et importe les modèles MongoDB
        """
        # Éviter l'importation multiple en développement
        import os
        if os.environ.get('RUN_MAIN', None) != 'true':
            return
        
        try:
            # Import des modèles MongoDB
            from . import mongo_models
            
            # Initialisation de MongoDB
            from django.conf import settings
            if hasattr(settings, 'init_mongodb'):
                settings.init_mongodb()
            
            print("✅ Application 'interventions' initialisée avec MongoDB")
            
        except Exception as e:
            print(f"⚠️  Erreur lors de l'initialisation de l'application: {e}")
            print("ℹ️  L'application continuera sans MongoDB")
