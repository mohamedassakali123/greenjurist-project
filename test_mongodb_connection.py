#!/usr/bin/env python
"""
Script de test pour vérifier l'intégration MongoDB avec le projet Django
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

def test_mongodb_integration():
    """Test complet de l'intégration MongoDB"""
    print("🔍 Test de l'intégration MongoDB")
    print("=" * 50)
    
    try:
        # Test 1: Import des modèles MongoDB
        print("📦 Test 1: Import des modèles MongoDB...")
        from interventions.mongo_models import DocumentPDF, FileMetadata, ActivityLog, log_activity
        print("✅ Modèles MongoDB importés avec succès")
        
        # Test 2: Connexion à MongoDB
        print("\n🔌 Test 2: Connexion à MongoDB...")
        from mongoengine import connect
        from django.conf import settings
        
        # Connexion à MongoDB
        connect(
            db=settings.MONGODB_CONFIG['db'],
            host=settings.MONGODB_CONFIG['host'],
            port=settings.MONGODB_CONFIG['port'],
            username=settings.MONGODB_CONFIG['username'],
            password=settings.MONGODB_CONFIG['password'],
            authentication_source=settings.MONGODB_CONFIG['authentication_source'],
        )
        print("✅ Connexion MongoDB établie")
        
        # Test 3: Création d'un document de test
        print("\n📄 Test 3: Création d'un document de test...")
        test_doc = DocumentPDF(
            title="Document de test - Intégration MongoDB",
            filename="test_integration.pdf",
            file_path="/media/documents/test_integration.pdf",
            file_size=1024000,  # 1MB
            description="Document de test pour vérifier l'intégration MongoDB",
            tags=["test", "integration", "mongodb"],
            created_by="test_user",
            is_public=True
        )
        test_doc.save()
        print(f"✅ Document de test créé avec l'ID: {test_doc.id}")
        
        # Test 4: Récupération du document
        print("\n🔍 Test 4: Récupération du document...")
        retrieved_doc = DocumentPDF.objects.get(id=test_doc.id)
        print(f"✅ Document récupéré: {retrieved_doc.title}")
        print(f"   - Taille: {retrieved_doc.file_size_mb} MB")
        print(f"   - Tags: {retrieved_doc.tags}")
        
        # Test 5: Création d'un log d'activité
        print("\n📝 Test 5: Création d'un log d'activité...")
        log_activity(
            action="mongodb_integration_test",
            user_id="test_user",
            details={
                "test_type": "integration",
                "document_id": str(test_doc.id),
                "status": "success"
            },
            ip_address="127.0.0.1",
            user_agent="MongoDB Integration Test Script"
        )
        print("✅ Log d'activité créé")
        
        # Test 6: Récupération des logs
        print("\n📊 Test 6: Récupération des logs...")
        recent_logs = ActivityLog.objects.all()[:5]
        print(f"✅ {recent_logs.count()} logs récupérés")
        for log in recent_logs:
            print(f"   - {log.action} par {log.user_id} à {log.timestamp}")
        
        # Test 7: Création de métadonnées de fichier
        print("\n📁 Test 7: Création de métadonnées de fichier...")
        file_metadata = FileMetadata(
            original_filename="test_file.pdf",
            stored_filename="uuid_test_file.pdf",
            file_path="/media/documents/uuid_test_file.pdf",
            file_size=2048000,  # 2MB
            mime_type="application/pdf",
            uploaded_by="test_user",
            related_demande_id=1,
            description="Fichier de test pour les métadonnées",
            tags=["test", "metadata"]
        )
        file_metadata.save()
        print(f"✅ Métadonnées créées avec l'ID: {file_metadata.id}")
        
        # Test 8: Statistiques
        print("\n📈 Test 8: Statistiques MongoDB...")
        total_docs = DocumentPDF.objects.count()
        total_files = FileMetadata.objects.count()
        total_logs = ActivityLog.objects.count()
        
        print(f"✅ Statistiques:")
        print(f"   - Documents PDF: {total_docs}")
        print(f"   - Fichiers: {total_files}")
        print(f"   - Logs d'activité: {total_logs}")
        
        # Test 9: Recherche par tags
        print("\n🏷️ Test 9: Recherche par tags...")
        docs_with_test_tag = DocumentPDF.objects.filter(tags__in=["test"])
        print(f"✅ {docs_with_test_tag.count()} documents trouvés avec le tag 'test'")
        
        # Test 10: Nettoyage des données de test
        print("\n🧹 Test 10: Nettoyage des données de test...")
        test_doc.delete()
        file_metadata.delete()
        print("✅ Données de test supprimées")
        
        print("\n🎉 Tous les tests MongoDB ont réussi !")
        print("✅ L'intégration MongoDB fonctionne correctement")
        
    except Exception as e:
        print(f"\n❌ Erreur lors du test MongoDB: {e}")
        print("\n🔧 Instructions pour résoudre le problème :")
        print("1. Assurez-vous que Docker Desktop est démarré")
        print("2. Exécutez : docker-compose up -d")
        print("3. Attendez que les services soient prêts (environ 30 secondes)")
        print("4. Relancez ce script")
        print("\n📋 Services à démarrer :")
        print("- PostgreSQL : localhost:5432")
        print("- MongoDB : localhost:27017")
        print("- Mongo Express : http://localhost:8081")
        return False
    
    return True

def test_postgresql_integration():
    """Test de l'intégration PostgreSQL (pour comparaison)"""
    print("\n🔍 Test de l'intégration PostgreSQL")
    print("=" * 50)
    
    try:
        from interventions.models import User, Demande, Commune
        
        # Test des modèles PostgreSQL
        total_users = User.objects.count()
        total_demandes = Demande.objects.count()
        total_communes = Commune.objects.count()
        
        print(f"✅ Statistiques PostgreSQL:")
        print(f"   - Utilisateurs: {total_users}")
        print(f"   - Demandes: {total_demandes}")
        print(f"   - Communes: {total_communes}")
        
        print("✅ L'intégration PostgreSQL fonctionne correctement")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test PostgreSQL: {e}")
        return False

def test_django_integration():
    """Test de l'intégration Django avec MongoDB"""
    print("\n🔍 Test de l'intégration Django")
    print("=" * 50)
    
    try:
        # Test de l'import des vues MongoDB
        from interventions.mongo_views import MONGODB_AVAILABLE
        print(f"✅ Vues MongoDB disponibles: {MONGODB_AVAILABLE}")
        
        # Test de l'import des modèles MongoDB
        from interventions.mongo_models import DocumentPDF, FileMetadata, ActivityLog
        print("✅ Modèles MongoDB importables")
        
        # Test de la configuration
        from django.conf import settings
        if hasattr(settings, 'MONGODB_CONFIG'):
            print("✅ Configuration MongoDB présente dans settings.py")
            print(f"   - Base de données: {settings.MONGODB_CONFIG['db']}")
            print(f"   - Hôte: {settings.MONGODB_CONFIG['host']}")
            print(f"   - Port: {settings.MONGODB_CONFIG['port']}")
        else:
            print("❌ Configuration MongoDB manquante dans settings.py")
            return False
        
        print("✅ L'intégration Django fonctionne correctement")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test Django: {e}")
        return False

def main():
    """Fonction principale de test"""
    print("🚀 Démarrage des tests d'intégration des bases de données")
    print("=" * 60)
    
    # Test Django
    django_ok = test_django_integration()
    
    # Test PostgreSQL
    postgresql_ok = test_postgresql_integration()
    
    # Test MongoDB
    mongodb_ok = test_mongodb_integration()
    
    # Résumé
    print("\n📋 Résumé des tests")
    print("=" * 30)
    print(f"Django: {'✅ OK' if django_ok else '❌ ERREUR'}")
    print(f"PostgreSQL: {'✅ OK' if postgresql_ok else '❌ ERREUR'}")
    print(f"MongoDB: {'✅ OK' if mongodb_ok else '❌ ERREUR'}")
    
    if django_ok and postgresql_ok and mongodb_ok:
        print("\n🎉 Toutes les intégrations fonctionnent correctement !")
        print("✅ Le projet est prêt à utiliser PostgreSQL et MongoDB")
    elif django_ok and postgresql_ok:
        print("\n⚠️ MongoDB n'est pas disponible mais PostgreSQL fonctionne")
        print("🔧 Pour activer MongoDB :")
        print("1. Démarrez Docker Desktop")
        print("2. Exécutez : docker-compose up -d")
        print("3. Attendez 30 secondes et relancez ce script")
    else:
        print("\n⚠️ Certaines intégrations ont échoué")
        print("🔧 Vérifiez la configuration des bases de données")

if __name__ == "__main__":
    main()
