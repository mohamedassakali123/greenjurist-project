#!/usr/bin/env python
"""
Script de test pour vérifier les fonctionnalités principales de GestionJ
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.test import Client
from django.urls import reverse
from interventions.models import User, Commune, Demande

def test_app():
    """Test des fonctionnalités principales"""
    print("🧪 Test de l'application GestionJ...")
    
    # Test 1: Vérifier que les modèles existent
    print("\n1. Vérification des modèles...")
    try:
        communes = Commune.objects.all()
        users = User.objects.all()
        demandes = Demande.objects.all()
        print(f"   ✅ {communes.count()} communes trouvées")
        print(f"   ✅ {users.count()} utilisateurs trouvés")
        print(f"   ✅ {demandes.count()} demandes trouvées")
    except Exception as e:
        print(f"   ❌ Erreur lors de la vérification des modèles: {e}")
        return False
    
    # Test 2: Vérifier les URLs principales
    print("\n2. Vérification des URLs...")
    client = Client()
    
    urls_to_test = [
        ('home', 'Page d\'accueil'),
        ('login', 'Page de connexion'),
        ('dashboard_admin', 'Dashboard admin'),
        ('liste_demandes', 'Liste des demandes'),
        ('gestion_communes', 'Gestion des communes'),
    ]
    
    for url_name, description in urls_to_test:
        try:
            response = client.get(reverse(url_name))
            if response.status_code in [200, 302]:  # 302 pour les redirections
                print(f"   ✅ {description}: OK")
            else:
                print(f"   ⚠️  {description}: Status {response.status_code}")
        except Exception as e:
            print(f"   ❌ {description}: Erreur - {e}")
    
    # Test 3: Vérifier les comptes de test
    print("\n3. Vérification des comptes de test...")
    test_accounts = [
        ('admin', 'admin123'),
        ('juriste1', 'juriste123'),
        ('maire_nuuk', 'maire123'),
        ('secretaire_nuuk', 'secretaire123'),
    ]
    
    for username, password in test_accounts:
        try:
            user = User.objects.get(username=username)
            print(f"   ✅ {username}: {user.get_role_display()}")
        except User.DoesNotExist:
            print(f"   ❌ {username}: Utilisateur non trouvé")
    
    print("\n🎉 Tests terminés !")
    print("\n📋 Comptes de test disponibles :")
    print("   👑 Admin : admin / admin123")
    print("   ⚖️  Juriste : juriste1 / juriste123")
    print("   🏛️  Maire : maire_nuuk / maire123")
    print("   📝 Secrétaire : secretaire_nuuk / secretaire123")
    
    return True

if __name__ == '__main__':
    test_app() 