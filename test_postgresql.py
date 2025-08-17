#!/usr/bin/env python
"""
Script de test pour vérifier la connexion PostgreSQL
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.db import connection, models
from django.core.management import execute_from_command_line
from interventions.models import User, Commune, Theme, Demande

def test_postgresql_connection():
    """Teste la connexion à PostgreSQL"""
    print("🐘 Test de connexion PostgreSQL")
    print("=" * 50)
    
    try:
        # Test de connexion basique
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()
            print(f"✅ Connexion PostgreSQL réussie")
            print(f"   Version: {version[0]}")
        
        # Test des modèles Django
        print("\n📊 Test des modèles Django:")
        
        # Test User
        user_count = User.objects.count()
        print(f"   👥 Utilisateurs: {user_count}")
        
        # Test Commune
        commune_count = Commune.objects.count()
        print(f"   🏘️  Communes: {commune_count}")
        
        # Test Theme
        theme_count = Theme.objects.count()
        print(f"   ⚖️  Thèmes: {theme_count}")
        
        # Test Demande
        demande_count = Demande.objects.count()
        print(f"   📋 Demandes: {demande_count}")
        
        # Test des requêtes complexes
        print("\n🔍 Test des requêtes complexes:")
        
        # Utilisateurs par rôle
        roles = User.objects.values('role').annotate(count=models.Count('id'))
        print("   👥 Utilisateurs par rôle:")
        for role in roles:
            role_name = dict(User.Role.choices)[role['role']]
            print(f"      • {role_name}: {role['count']}")
        
        # Demandes par statut
        statuses = Demande.objects.values('status').annotate(count=models.Count('id'))
        print("   📋 Demandes par statut:")
        for status in statuses:
            status_name = dict(Demande.Status.choices)[status['status']]
            print(f"      • {status_name}: {status['count']}")
        
        # Test de jointure
        demandes_with_commune = Demande.objects.select_related('commune', 'theme').count()
        print(f"   🔗 Demandes avec commune et thème: {demandes_with_commune}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

def test_django_management():
    """Teste les commandes de gestion Django"""
    print("\n🔧 Test des commandes Django:")
    
    try:
        # Test de la commande check
        from django.core.management import call_command
        call_command('check')
        print("   ✅ python manage.py check - OK")
        
        # Test de la commande showmigrations
        call_command('showmigrations')
        print("   ✅ python manage.py showmigrations - OK")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False

def test_database_performance():
    """Teste les performances de la base de données"""
    print("\n⚡ Test des performances:")
    
    try:
        import time
        
        # Test de temps de réponse pour les requêtes
        start_time = time.time()
        users = list(User.objects.all())
        user_time = time.time() - start_time
        
        start_time = time.time()
        demandes = list(Demande.objects.select_related('commune', 'theme', 'created_by').all())
        demande_time = time.time() - start_time
        
        print(f"   👥 Récupération {len(users)} utilisateurs: {user_time:.3f}s")
        print(f"   📋 Récupération {len(demandes)} demandes avec relations: {demande_time:.3f}s")
        
        # Test de requête complexe
        start_time = time.time()
        complex_query = Demande.objects.filter(
            status='submitted'
        ).select_related(
            'commune', 'theme', 'created_by'
        ).prefetch_related(
            'pieces_jointes'
        )
        complex_results = list(complex_query)
        complex_time = time.time() - start_time
        
        print(f"   🔍 Requête complexe: {complex_time:.3f}s")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur de performance: {e}")
        return False

def main():
    """Fonction principale"""
    print("🐘 Test complet PostgreSQL - TAG Interventions")
    print("=" * 60)
    
    # Test de connexion
    connection_ok = test_postgresql_connection()
    
    # Test des commandes Django
    django_ok = test_django_management()
    
    # Test des performances
    performance_ok = test_database_performance()
    
    print("\n" + "=" * 60)
    if connection_ok and django_ok and performance_ok:
        print("✅ Tous les tests PostgreSQL sont passés !")
        print("🎉 La base de données PostgreSQL fonctionne parfaitement")
        print("\n🌐 Accès: http://127.0.0.1:8000/")
        print("   • Connectez-vous avec les utilisateurs de test")
        print("   • Vérifiez que toutes les fonctionnalités marchent")
        return True
    else:
        print("❌ Certains tests ont échoué")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


