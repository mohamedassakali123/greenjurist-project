#!/usr/bin/env python
"""
Test des boutons d'action pour les juristes
"""

import os
import sys
import django
from django.test import Client
from django.urls import reverse

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import User, Demande, Commune, Theme

def test_boutons_juriste():
    """Test des boutons d'action pour les juristes"""
    print("🔍 Test des boutons d'action pour les juristes")
    print("=" * 60)
    
    # Créer un utilisateur juriste
    juriste, created = User.objects.get_or_create(
        username='test_juriste',
        defaults={
            'email': 'juriste@test.com',
            'first_name': 'Test',
            'last_name': 'Juriste',
            'role': 'jurist',
            'is_active': True
        }
    )
    
    # Créer une commune
    commune, created = Commune.objects.get_or_create(
        name='Test Commune Juriste',
        defaults={'code_insee': '33333'}
    )
    
    # Créer un thème
    theme, created = Theme.objects.get_or_create(
        name='Test Theme Juriste',
        defaults={
            'category': 'civil',
            'description': 'Thème de test pour juriste',
            'is_active': True
        }
    )
    
    # Créer un utilisateur maire pour créer une demande
    maire, created = User.objects.get_or_create(
        username='test_maire',
        defaults={
            'email': 'maire@test.com',
            'first_name': 'Test',
            'last_name': 'Maire',
            'role': 'mayor',
            'is_active': True,
            'commune': commune
        }
    )
    
    # Créer une demande
    demande = Demande.objects.create(
        title='Test Boutons Juriste',
        description='Test des boutons d\'action pour les juristes',
        commune=commune,
        theme=theme,
        created_by=maire,
        status='submitted'
    )
    
    print(f"✅ Demande créée: {demande.title} (ID: {demande.id})")
    
    # Tester la page de détail avec le juriste
    client = Client()
    client.force_login(juriste)
    
    response = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
    print(f"✅ Status de la page: {response.status_code}")
    
    if response.status_code == 200:
        content = response.content.decode()
        
        # Vérifier que les boutons sont présents
        if 'Répondre' in content:
            print("✅ Bouton 'Répondre' trouvé")
        else:
            print("❌ Bouton 'Répondre' non trouvé")
        
        if 'Modifier' in content:
            print("✅ Bouton 'Modifier' trouvé")
        else:
            print("❌ Bouton 'Modifier' non trouvé")
        
        if 'Archiver' in content:
            print("✅ Bouton 'Archiver' trouvé")
        else:
            print("❌ Bouton 'Archiver' non trouvé")
        
        # Vérifier les liens
        if f'href="/demandes/{demande.id}/repondre/"' in content:
            print("✅ Lien 'Répondre' correct")
        else:
            print("❌ Lien 'Répondre' incorrect")
        
        if f'href="/demandes/{demande.id}/modifier/"' in content:
            print("✅ Lien 'Modifier' correct")
        else:
            print("❌ Lien 'Modifier' incorrect")
        
        if f'href="/demandes/{demande.id}/archiver/"' in content:
            print("✅ Lien 'Archiver' correct")
        else:
            print("❌ Lien 'Archiver' incorrect")
        
        # Tester l'accès aux pages d'action
        print("\n🔧 Test d'accès aux pages d'action...")
        
        # Test page répondre
        response_repondre = client.get(reverse('repondre_demande', kwargs={'demande_id': demande.id}))
        print(f"✅ Page répondre: {response_repondre.status_code}")
        
        # Test page modifier (ne devrait pas être accessible au juriste)
        response_modifier = client.get(reverse('modifier_demande', kwargs={'demande_id': demande.id}))
        print(f"✅ Page modifier: {response_modifier.status_code}")
        
        # Test page archiver
        response_archiver = client.get(reverse('archiver_demande', kwargs={'demande_id': demande.id}))
        print(f"✅ Page archiver: {response_archiver.status_code}")
        
        # Afficher l'URL pour test manuel
        print(f"\n🌐 **URL pour test manuel :**")
        print(f"   Page de détail: http://localhost:8000/demandes/{demande.id}/")
        print(f"   Utilisateur juriste: {juriste.username}")
        print(f"   Mot de passe: (utilisez un mot de passe existant)")
        
    else:
        print(f"❌ Erreur d'accès à la page: {response.status_code}")
    
    # Nettoyer
    demande.delete()
    maire.delete()
    juriste.delete()
    
    print(f"\n🎉 Test des boutons terminé !")

if __name__ == '__main__':
    test_boutons_juriste()

