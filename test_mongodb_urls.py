#!/usr/bin/env python
"""
Script de test des URLs MongoDB
Teste l'accessibilité des nouvelles pages MongoDB
"""

import os
import sys
import django
from django.test import Client
from django.urls import reverse

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

def test_mongodb_urls():
    """Teste les URLs MongoDB"""
    print("🔍 Test des URLs MongoDB")
    print("=" * 50)
    
    client = Client()
    
    # URLs à tester
    urls_to_test = [
        ('mongo_dashboard', 'Dashboard MongoDB'),
        ('mongo_demande_upload', 'Upload de documents'),
        ('mongo_demandes_liste', 'Liste des demandes avec documents'),
        ('mongo_api_documents', 'API Documents'),
        ('mongo_api_logs', 'API Logs'),
    ]
    
    for url_name, description in urls_to_test:
        try:
            response = client.get(reverse(url_name))
            if response.status_code == 200:
                print(f"✅ {description}: OK (200)")
            elif response.status_code == 302:
                print(f"⚠️  {description}: Redirection (302) - probablement login requis")
            else:
                print(f"❌ {description}: Erreur ({response.status_code})")
        except Exception as e:
            print(f"❌ {description}: Exception - {e}")
    
    print("\n🎯 Test des URLs principales (PostgreSQL)")
    print("=" * 50)
    
    # URLs principales à tester (avec les bons noms)
    main_urls = [
        ('login', 'Page de connexion'),
        ('dashboard_admin', 'Dashboard admin'),
        ('liste_demandes', 'Liste des demandes'),
        ('gestion_utilisateurs', 'Gestion des utilisateurs'),
    ]
    
    for url_name, description in main_urls:
        try:
            response = client.get(reverse(url_name))
            if response.status_code == 200:
                print(f"✅ {description}: OK (200)")
            elif response.status_code == 302:
                print(f"⚠️  {description}: Redirection (302) - probablement login requis")
            else:
                print(f"❌ {description}: Erreur ({response.status_code})")
        except Exception as e:
            print(f"❌ {description}: Exception - {e}")

if __name__ == '__main__':
    print("🚀 Test des URLs du projet GreenJurist")
    print("=" * 60)
    test_mongodb_urls()
    print("\n✅ Test terminé !")
