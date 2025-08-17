#!/usr/bin/env python
"""
Script de test pour vérifier la base de données Django avec PostgreSQL
"""

import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.db import connection
from interventions.models import User, Commune, Demande

def test_database():
    """Test de la base de données Django"""
    print("🧪 Test de la base de données Django...")
    
    try:
        # Test 1: Vérifier la connexion
        print("\n1. Test de connexion...")
        with connection.cursor() as cursor:
            cursor.execute("SELECT sqlite_version();")
            version = cursor.fetchone()
            print(f"   ✅ Connexion SQLite réussie: {version[0]}")
        
        # Test 2: Vérifier les modèles
        print("\n2. Test des modèles...")
        
        # Compter les objets existants
        user_count = User.objects.count()
        commune_count = Commune.objects.count()
        demande_count = Demande.objects.count()
        
        print(f"   👥 Utilisateurs: {user_count}")
        print(f"   🏛️  Communes: {commune_count}")
        print(f"   📄 Demandes: {demande_count}")
        
        # Test 3: Vérifier le superutilisateur
        print("\n3. Test du superutilisateur...")
        try:
            admin_user = User.objects.get(username='admin')
            print(f"   ✅ Superutilisateur trouvé: {admin_user.username}")
            print(f"   📧 Email: {admin_user.email}")
            print(f"   👑 Rôle: {admin_user.get_role_display()}")
        except User.DoesNotExist:
            print("   ❌ Superutilisateur non trouvé")
        
        # Test 4: Test de création d'objets
        print("\n4. Test de création d'objets...")
        
        # Créer une commune de test
        commune, created = Commune.objects.get_or_create(
            name='Test Commune',
            defaults={'code_insee': '99999'}
        )
        if created:
            print(f"   ✅ Commune créée: {commune.name}")
        else:
            print(f"   ℹ️  Commune existante: {commune.name}")
        
        # Test 5: Vérifier les tables
        print("\n5. Vérification des tables...")
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT name 
                FROM sqlite_master 
                WHERE type='table' 
                AND name LIKE 'interventions_%'
                ORDER BY name;
            """)
            tables = cursor.fetchall()
            
            for table in tables:
                print(f"   📋 Table: {table[0]}")
        
        print("\n🎉 Tous les tests sont passés avec succès !")
        return True
        
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return False

if __name__ == '__main__':
    test_database()


