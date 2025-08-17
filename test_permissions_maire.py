#!/usr/bin/env python
"""
Script pour tester les permissions des maires
Vérifie que les maires ne voient que leurs demandes
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import Demande, User, Commune
from interventions.views import _can_view_demande

def test_permissions_maire():
    """Tester les permissions des maires"""
    
    print("🔍 TEST DES PERMISSIONS MAIRE")
    print("=" * 50)
    
    # 1. Récupérer tous les utilisateurs
    users = User.objects.all()
    print(f"\n👥 Utilisateurs totaux : {users.count()}")
    
    for user in users:
        print(f"  - {user.get_full_name()} ({user.username}) - Rôle: {user.role} - Commune: {user.commune.name if user.commune else 'Aucune'}")
    
    # 2. Récupérer toutes les demandes
    demandes = Demande.objects.all()
    print(f"\n📄 Demandes totales : {demandes.count()}")
    
    for demande in demandes:
        print(f"  - Demande #{demande.id} : {demande.title} - Commune: {demande.commune.name} - Créée par: {demande.created_by.get_full_name()}")
    
    # 3. Tester les permissions pour chaque utilisateur
    print(f"\n🔐 TEST DES PERMISSIONS PAR UTILISATEUR")
    print("-" * 50)
    
    for user in users:
        print(f"\n👤 {user.get_full_name()} ({user.role})")
        if user.commune:
            print(f"   Commune : {user.commune.name}")
        else:
            print(f"   Commune : Aucune")
        
        demandes_visibles = 0
        for demande in demandes:
            can_view = _can_view_demande(user, demande)
            if can_view:
                demandes_visibles += 1
                print(f"   ✅ Peut voir Demande #{demande.id} : {demande.title}")
            else:
                print(f"   ❌ Ne peut pas voir Demande #{demande.id} : {demande.title}")
        
        print(f"   📊 Total demandes visibles : {demandes_visibles}/{demandes.count()}")
    
    # 4. Test spécifique pour les maires
    print(f"\n🏛️  TEST SPÉCIFIQUE POUR LES MAIRES")
    print("-" * 50)
    
    maires = User.objects.filter(role='mayor')
    for maire in maires:
        print(f"\n👨‍💼 Maire : {maire.get_full_name()}")
        if maire.commune:
            demandes_commune = demandes.filter(commune=maire.commune)
            print(f"   Commune : {maire.commune.name}")
            print(f"   Demandes de sa commune : {demandes_commune.count()}")
            
            for demande in demandes_commune:
                print(f"     - Demande #{demande.id} : {demande.title}")
        else:
            print(f"   ⚠️  Aucune commune assignée !")

if __name__ == '__main__':
    test_permissions_maire()
