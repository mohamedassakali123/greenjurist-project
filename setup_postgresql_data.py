#!/usr/bin/env python
"""
Script d'initialisation des données de test pour PostgreSQL
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from interventions.models import User, Commune, Theme, Demande

def setup_test_data():
    """Initialise les données de test"""
    print("🚀 Initialisation des données de test pour PostgreSQL")
    print("=" * 60)
    
    # Créer les communes
    print("🏘️  Création des communes...")
    communes_data = [
        {'name': 'Nuuk', 'code_insee': '39001'},
        {'name': 'Sisimiut', 'code_insee': '39002'},
        {'name': 'Ilulissat', 'code_insee': '39003'},
        {'name': 'Qaqortoq', 'code_insee': '39004'},
        {'name': 'Aasiaat', 'code_insee': '39005'},
    ]
    
    communes = []
    for commune_data in communes_data:
        commune, created = Commune.objects.get_or_create(
            code_insee=commune_data['code_insee'],
            defaults=commune_data
        )
        communes.append(commune)
        status = "✅ Créé" if created else "⚠️  Existant"
        print(f"   {status}: {commune.name}")
    
    # Créer les thèmes juridiques
    print("\n⚖️  Création des thèmes juridiques...")
    themes_data = [
        {'name': 'Droit foncier', 'category': 'property', 'description': 'Litiges liés à la propriété foncière'},
        {'name': 'Droit administratif', 'category': 'administrative', 'description': 'Conflits avec l\'administration'},
        {'name': 'Droit civil', 'category': 'civil', 'description': 'Litiges civils et commerciaux'},
        {'name': 'Droit environnemental', 'category': 'environmental', 'description': 'Questions environnementales'},
        {'name': 'Droit de l\'urbanisme', 'category': 'urban', 'description': 'Thème général pour les demandes non spécifiques'},
    ]
    
    themes = []
    for theme_data in themes_data:
        theme, created = Theme.objects.get_or_create(
            name=theme_data['name'],
            defaults=theme_data
        )
        themes.append(theme)
        status = "✅ Créé" if created else "⚠️  Existant"
        print(f"   {status}: {theme.name}")
    
    # Créer les utilisateurs de test
    print("\n👥 Création des utilisateurs de test...")
    
    # Récupérer le superutilisateur admin
    admin_user = User.objects.get(username='admin')
    admin_user.set_password('admin123')
    admin_user.role = 'admin'
    admin_user.commune = communes[0]  # Nuuk
    admin_user.save()
    print("   ✅ Admin mis à jour")
    
    # Créer les juristes
    juristes_data = [
        {
            'username': 'juriste1',
            'email': 'juriste1@gestionj.gl',
            'first_name': 'Marie',
            'last_name': 'Dupont',
            'role': 'jurist',
            'commune': communes[0],  # Nuuk
            'password': 'juriste123'
        },
        {
            'username': 'juriste2',
            'email': 'juriste2@gestionj.gl',
            'first_name': 'Pierre',
            'last_name': 'Martin',
            'role': 'jurist',
            'commune': communes[1],  # Sisimiut
            'password': 'juriste123'
        }
    ]
    
    for juriste_data in juristes_data:
        user, created = User.objects.get_or_create(
            username=juriste_data['username'],
            defaults={
                'email': juriste_data['email'],
                'first_name': juriste_data['first_name'],
                'last_name': juriste_data['last_name'],
                'role': juriste_data['role'],
                'commune': juriste_data['commune'],
                'is_staff': True,
                'is_active': True
            }
        )
        if created:
            user.set_password(juriste_data['password'])
            user.save()
            print(f"   ✅ Juriste créé: {user.get_full_name()}")
        else:
            print(f"   ⚠️  Juriste existant: {user.get_full_name()}")
    
    # Créer les maires
    maires_data = [
        {
            'username': 'maire@nuuk.gl',
            'email': 'maire@nuuk.gl',
            'first_name': 'Hans',
            'last_name': 'Jensen',
            'role': 'mayor',
            'commune': communes[0],  # Nuuk
            'password': 'maire123'
        },
        {
            'username': 'maire@sisimiut.gl',
            'email': 'maire@sisimiut.gl',
            'first_name': 'Anna',
            'last_name': 'Olsen',
            'role': 'mayor',
            'commune': communes[1],  # Sisimiut
            'password': 'maire123'
        }
    ]
    
    for maire_data in maires_data:
        user, created = User.objects.get_or_create(
            username=maire_data['username'],
            defaults={
                'email': maire_data['email'],
                'first_name': maire_data['first_name'],
                'last_name': maire_data['last_name'],
                'role': maire_data['role'],
                'commune': maire_data['commune'],
                'is_staff': False,
                'is_active': True
            }
        )
        if created:
            user.set_password(maire_data['password'])
            user.save()
            print(f"   ✅ Maire créé: {user.get_full_name()}")
        else:
            print(f"   ⚠️  Maire existant: {user.get_full_name()}")
    
    # Créer les secrétaires
    secretaires_data = [
        {
            'username': 'secretaire@nuuk.gl',
            'email': 'secretaire@nuuk.gl',
            'first_name': 'Eva',
            'last_name': 'Nielsen',
            'role': 'secretary',
            'commune': communes[0],  # Nuuk
            'password': 'secretaire123'
        },
        {
            'username': 'secretaire@sisimiut.gl',
            'email': 'secretaire@sisimiut.gl',
            'first_name': 'Lars',
            'last_name': 'Hansen',
            'role': 'secretary',
            'commune': communes[1],  # Sisimiut
            'password': 'secretaire123'
        }
    ]
    
    for secretaire_data in secretaires_data:
        user, created = User.objects.get_or_create(
            username=secretaire_data['username'],
            defaults={
                'email': secretaire_data['email'],
                'first_name': secretaire_data['first_name'],
                'last_name': secretaire_data['last_name'],
                'role': secretaire_data['role'],
                'commune': secretaire_data['commune'],
                'is_staff': False,
                'is_active': True
            }
        )
        if created:
            user.set_password(secretaire_data['password'])
            user.save()
            print(f"   ✅ Secrétaire créé: {user.get_full_name()}")
        else:
            print(f"   ⚠️  Secrétaire existant: {user.get_full_name()}")
    
    # Créer quelques demandes de test
    print("\n📋 Création des demandes de test...")
    
    demandes_data = [
        {
            'title': 'Litige foncier - Parcelle 123',
            'description': 'Conflit de propriété sur une parcelle de terrain entre deux propriétaires.',
            'commune': communes[0],
            'theme': themes[0],  # Droit foncier
            'status': 'submitted',
            'created_by': User.objects.get(username='maire@nuuk.gl')
        },
        {
            'title': 'Permis de construire refusé',
            'description': 'Refus de permis de construire pour un projet de logement social.',
            'commune': communes[1],
            'theme': themes[1],  # Droit administratif
            'status': 'in_review',
            'created_by': User.objects.get(username='maire@sisimiut.gl')
        },
        {
            'title': 'Pollution industrielle',
            'description': 'Plainte concernant la pollution d\'une rivière par une usine locale.',
            'commune': communes[2],
            'theme': themes[3],  # Droit environnemental
            'status': 'completed',
            'created_by': User.objects.get(username='juriste1')
        }
    ]
    
    for i, demande_data in enumerate(demandes_data, 1):
        demande, created = Demande.objects.get_or_create(
            title=demande_data['title'],
            defaults=demande_data
        )
        status = "✅ Créée" if created else "⚠️  Existante"
        print(f"   {status}: {demande.title}")
    
    print("\n" + "=" * 60)
    print("✅ Données de test initialisées avec succès !")
    print("\n👤 Utilisateurs de test créés :")
    print("   • admin / admin123 (Administrateur)")
    print("   • juriste1 / juriste123 (Juriste)")
    print("   • juriste2 / juriste123 (Juriste)")
    print("   • maire@nuuk.gl / maire123 (Maire)")
    print("   • maire@sisimiut.gl / maire123 (Maire)")
    print("   • secretaire@nuuk.gl / secretaire123 (Secrétaire)")
    print("   • secretaire@sisimiut.gl / secretaire123 (Secrétaire)")
    
    print(f"\n🏘️  Communes créées : {Commune.objects.count()}")
    print(f"⚖️  Thèmes créés : {Theme.objects.count()}")
    print(f"📋 Demandes créées : {Demande.objects.count()}")
    print(f"👥 Utilisateurs totaux : {User.objects.count()}")
    
    return True

if __name__ == "__main__":
    try:
        setup_test_data()
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation : {e}")
        sys.exit(1)


