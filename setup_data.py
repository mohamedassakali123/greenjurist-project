#!/usr/bin/env python
"""
Script d'initialisation des données pour GreenJurist
Créé des communes et des utilisateurs de test
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from interventions.models import Commune, User

def create_communes():
    """Créé les communes de base"""
    communes_data = [
        {
            'nom': 'Nuuk',
            'code_postal': '3900',
            'description': 'Capitale du Groenland'
        },
        {
            'nom': 'Sisimiut',
            'code_postal': '3911',
            'description': 'Deuxième plus grande ville du Groenland'
        },
        {
            'nom': 'Ilulissat',
            'code_postal': '3952',
            'description': 'Ville côtière célèbre pour ses icebergs'
        },
        {
            'nom': 'Qaqortoq',
            'code_postal': '3920',
            'description': 'Plus grande ville du sud du Groenland'
        },
        {
            'nom': 'Aasiaat',
            'code_postal': '3950',
            'description': 'Ville portuaire importante'
        }
    ]
    
    communes_created = []
    for commune_data in communes_data:
        commune, created = Commune.objects.get_or_create(
            nom=commune_data['nom'],
            defaults=commune_data
        )
        if created:
            print(f"✅ Commune créée : {commune.nom}")
        else:
            print(f"ℹ️  Commune existante : {commune.nom}")
        communes_created.append(commune)
    
    return communes_created

def create_users(communes):
    """Créé les utilisateurs de test"""
    users_data = [
        # Administrateur
        {
            'username': 'admin',
            'email': 'admin@greenjurist.gl',
            'first_name': 'Admin',
            'last_name': 'GreenJurist',
            'role': 'admin',
            'commune': None,
            'password': 'admin123'
        },
        # Juristes
        {
            'username': 'juriste1',
            'email': 'juriste1@greenjurist.gl',
            'first_name': 'Marie',
            'last_name': 'Larsen',
            'role': 'juriste',
            'commune': None,
            'password': 'juriste123'
        },
        {
            'username': 'juriste2',
            'email': 'juriste2@greenjurist.gl',
            'first_name': 'Peter',
            'last_name': 'Nielsen',
            'role': 'juriste',
            'commune': None,
            'password': 'juriste123'
        },
        # Maires
        {
            'username': 'maire_nuuk',
            'email': 'maire@nuuk.gl',
            'first_name': 'Hans',
            'last_name': 'Olsen',
            'role': 'maire',
            'commune': communes[0],  # Nuuk
            'password': 'maire123'
        },
        {
            'username': 'maire_sisimiut',
            'email': 'maire@sisimiut.gl',
            'first_name': 'Anna',
            'last_name': 'Pedersen',
            'role': 'maire',
            'commune': communes[1],  # Sisimiut
            'password': 'maire123'
        },
        # Secrétaires
        {
            'username': 'secretaire_nuuk',
            'email': 'secretaire@nuuk.gl',
            'first_name': 'Eva',
            'last_name': 'Hansen',
            'role': 'secretaire',
            'commune': communes[0],  # Nuuk
            'password': 'secretaire123'
        },
        {
            'username': 'secretaire_sisimiut',
            'email': 'secretaire@sisimiut.gl',
            'first_name': 'Lars',
            'last_name': 'Jensen',
            'role': 'secretaire',
            'commune': communes[1],  # Sisimiut
            'password': 'secretaire123'
        },
        {
            'username': 'secretaire_ilulissat',
            'email': 'secretaire@ilulissat.gl',
            'first_name': 'Sofia',
            'last_name': 'Andersen',
            'role': 'secretaire',
            'commune': communes[2],  # Ilulissat
            'password': 'secretaire123'
        }
    ]
    
    for user_data in users_data:
        password = user_data.pop('password')
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults=user_data
        )
        if created:
            user.set_password(password)
            user.save()
            print(f"✅ Utilisateur créé : {user.username} ({user.get_role_display()})")
        else:
            print(f"ℹ️  Utilisateur existant : {user.username}")

def create_sample_demandes():
    """Créé quelques demandes d'exemple"""
    from interventions.models import Demande
    
    # Récupérer les utilisateurs
    admin = User.objects.get(username='admin')
    juriste1 = User.objects.get(username='juriste1')
    maire_nuuk = User.objects.get(username='maire_nuuk')
    secretaire_nuuk = User.objects.get(username='secretaire_nuuk')
    commune_nuuk = Commune.objects.get(nom='Nuuk')
    commune_sisimiut = Commune.objects.get(nom='Sisimiut')
    
    demandes_data = [
        {
            'titre': 'Question sur la réglementation des déchets',
            'description': 'Notre commune souhaite mettre en place un nouveau système de collecte des déchets. Nous avons besoin d\'informations sur les obligations légales et les bonnes pratiques.',
            'commune': commune_nuuk,
            'demandeur': maire_nuuk,
            'juriste_assigne': juriste1,
            'statut': 'en_cours'
        },
        {
            'titre': 'Conflit de voisinage - Bruit',
            'description': 'Un habitant se plaint du bruit causé par une entreprise locale. Nous devons comprendre les droits et obligations de chaque partie.',
            'commune': commune_sisimiut,
            'demandeur': secretaire_nuuk,
            'juriste_assigne': None,
            'statut': 'en_attente'
        },
        {
            'titre': 'Permis de construire - Zone protégée',
            'description': 'Un projet de construction dans une zone environnementale protégée nécessite des clarifications juridiques.',
            'commune': commune_nuuk,
            'demandeur': maire_nuuk,
            'juriste_assigne': juriste1,
            'statut': 'terminee',
            'reponse_juridique': 'Après analyse de la situation, voici les points importants à considérer...'
        }
    ]
    
    for demande_data in demandes_data:
        demande, created = Demande.objects.get_or_create(
            titre=demande_data['titre'],
            defaults=demande_data
        )
        if created:
            print(f"✅ Demande créée : {demande.titre}")
        else:
            print(f"ℹ️  Demande existante : {demande.titre}")

def main():
    """Fonction principale"""
    print("🚀 Initialisation de GreenJurist...")
    print("=" * 50)
    
    # Créer les communes
    print("\n📋 Création des communes...")
    communes = create_communes()
    
    # Créer les utilisateurs
    print("\n👥 Création des utilisateurs...")
    create_users(communes)
    
    # Créer des demandes d'exemple
    print("\n📄 Création des demandes d'exemple...")
    create_sample_demandes()
    
    print("\n" + "=" * 50)
    print("✅ Initialisation terminée !")
    print("\n📝 Comptes de test créés :")
    print("   - Admin : admin / admin123")
    print("   - Juriste : juriste1 / juriste123")
    print("   - Maire : maire_nuuk / maire123")
    print("   - Secrétaire : secretaire_nuuk / secretaire123")
    print("\n🌐 Lancez le serveur avec : python manage.py runserver")

if __name__ == '__main__':
    main() 