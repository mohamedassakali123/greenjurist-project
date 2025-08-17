#!/usr/bin/env python
"""
Script d'initialisation de la base de données pour GestionJ
Crée des utilisateurs de test et des communes pour démarrer l'application
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from interventions.models import User, Commune, Demande
from django.db import transaction

User = get_user_model()

def create_test_data():
    """Crée des données de test pour l'application"""
    
    print("🔧 Initialisation de la base de données GestionJ...")
    
    with transaction.atomic():
        # ========================================================================
        # CRÉATION DES COMMUNES
        # ========================================================================
        print("📋 Création des communes...")
        
        communes_data = [
            {'name': 'Nuuk', 'code_insee': '12345'},
            {'name': 'Sisimiut', 'code_insee': '12346'},
            {'name': 'Ilulissat', 'code_insee': '12347'},
            {'name': 'Qaqortoq', 'code_insee': '12348'},
            {'name': 'Aasiaat', 'code_insee': '12349'},
        ]
        
        communes = {}
        for commune_data in communes_data:
            commune, created = Commune.objects.get_or_create(
                code_insee=commune_data['code_insee'],
                defaults=commune_data
            )
            communes[commune.name] = commune
            if created:
                print(f"  ✅ Commune créée : {commune.name}")
            else:
                print(f"  ℹ️  Commune existante : {commune.name}")
        
        # ========================================================================
        # CRÉATION DES UTILISATEURS
        # ========================================================================
        print("\n👥 Création des utilisateurs...")
        
        users_data = [
            # Administrateur
            {
                'username': 'admin',
                'email': 'admin@gestionj.gl',
                'first_name': 'Admin',
                'last_name': 'Système',
                'role': 'admin',
                'commune': None,
                'password': 'admin123'
            },
            # Juristes
            {
                'username': 'juriste1',
                'email': 'juriste1@gestionj.gl',
                'first_name': 'Marie',
                'last_name': 'Dupont',
                'role': 'jurist',
                'commune': None,
                'password': 'juriste123'
            },
            {
                'username': 'juriste2',
                'email': 'juriste2@gestionj.gl',
                'first_name': 'Pierre',
                'last_name': 'Martin',
                'role': 'jurist',
                'commune': None,
                'password': 'juriste123'
            },
            # Maires
            {
                'username': 'maire_nuuk',
                'email': 'maire@nuuk.gl',
                'first_name': 'Hans',
                'last_name': 'Jensen',
                'role': 'mayor',
                'commune': communes['Nuuk'],
                'password': 'maire123'
            },
            {
                'username': 'maire_sisimiut',
                'email': 'maire@sisimiut.gl',
                'first_name': 'Anna',
                'last_name': 'Olsen',
                'role': 'mayor',
                'commune': communes['Sisimiut'],
                'password': 'maire123'
            },
            # Secrétaires
            {
                'username': 'secretaire_nuuk',
                'email': 'secretaire@nuuk.gl',
                'first_name': 'Eva',
                'last_name': 'Nielsen',
                'role': 'secretary',
                'commune': communes['Nuuk'],
                'password': 'secretaire123'
            },
            {
                'username': 'secretaire_sisimiut',
                'email': 'secretaire@sisimiut.gl',
                'first_name': 'Lars',
                'last_name': 'Pedersen',
                'role': 'secretary',
                'commune': communes['Sisimiut'],
                'password': 'secretaire123'
            },
        ]
        
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'role': user_data['role'],
                    'commune': user_data['commune'],
                }
            )
            
            if created:
                user.set_password(user_data['password'])
                user.save()
                print(f"  ✅ Utilisateur créé : {user.get_full_name()} ({user.get_role_display()})")
            else:
                print(f"  ℹ️  Utilisateur existant : {user.get_full_name()}")
        
        # ========================================================================
        # CRÉATION DES DEMANDES DE TEST
        # ========================================================================
        print("\n📄 Création des demandes de test...")
        
        demandes_data = [
            {
                'title': 'Demande d\'avis sur projet immobilier',
                'description': 'Nous souhaitons construire un nouveau centre commercial dans le centre-ville. Nous avons besoin d\'un avis juridique sur les aspects réglementaires.',
                'status': 'submitted',
                'commune': communes['Nuuk'],
                'created_by': User.objects.get(username='maire_nuuk')
            },
            {
                'title': 'Question sur la réglementation environnementale',
                'description': 'Notre commune souhaite mettre en place un système de tri sélectif. Quelles sont les obligations légales ?',
                'status': 'in_review',
                'commune': communes['Sisimiut'],
                'created_by': User.objects.get(username='maire_sisimiut')
            },
            {
                'title': 'Conflit de voisinage',
                'description': 'Un conflit oppose deux propriétaires sur la limite de propriété. Nous avons besoin d\'une médiation juridique.',
                'status': 'completed',
                'commune': communes['Nuuk'],
                'created_by': User.objects.get(username='secretaire_nuuk')
            },
            {
                'title': 'Demande de subvention',
                'description': 'Nous souhaitons demander une subvention pour rénover l\'école municipale. Aide juridique nécessaire.',
                'status': 'draft',
                'commune': communes['Ilulissat'],
                'created_by': User.objects.get(username='maire_nuuk')  # Utilisateur temporaire
            },
        ]
        
        for demande_data in demandes_data:
            demande, created = Demande.objects.get_or_create(
                title=demande_data['title'],
                defaults=demande_data
            )
            if created:
                print(f"  ✅ Demande créée : {demande.title}")
            else:
                print(f"  ℹ️  Demande existante : {demande.title}")
    
    print("\n🎉 Initialisation terminée avec succès !")
    print("\n📋 Comptes de test créés :")
    print("  👑 Admin : admin / admin123")
    print("  ⚖️  Juriste 1 : juriste1 / juriste123")
    print("  ⚖️  Juriste 2 : juriste2 / juriste123")
    print("  🏛️  Maire Nuuk : maire_nuuk / maire123")
    print("  🏛️  Maire Sisimiut : maire_sisimiut / maire123")
    print("  📝 Secrétaire Nuuk : secretaire_nuuk / secretaire123")
    print("  📝 Secrétaire Sisimiut : secretaire_sisimiut / secretaire123")
    print("\n🚀 Vous pouvez maintenant lancer le serveur avec : python manage.py runserver")

if __name__ == '__main__':
    try:
        create_test_data()
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation : {e}")
        sys.exit(1) 
 