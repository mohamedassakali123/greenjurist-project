#!/usr/bin/env python
"""
Test simple pour vérifier l'affichage des pièces jointes
"""

import os
import sys
import django
from django.test import Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import User, Demande, PieceJointe, Commune, Theme

def test_simple():
    """Test simple pour vérifier l'affichage"""
    print("🔍 Test simple des pièces jointes")
    print("=" * 50)
    
    # Créer un utilisateur admin (qui peut tout voir)
    admin_user, created = User.objects.get_or_create(
        username='admin_test',
        defaults={
            'email': 'admin@test.com',
            'first_name': 'Admin',
            'last_name': 'Test',
            'role': 'admin',
            'is_active': True
        }
    )
    
    # Créer une commune
    commune, created = Commune.objects.get_or_create(
        name='Test Commune Simple',
        defaults={'code_insee': '77777'}
    )
    
    # Créer un thème
    theme, created = Theme.objects.get_or_create(
        name='Test Theme Simple',
        defaults={
            'category': 'civil',
            'description': 'Thème de test simple',
            'is_active': True
        }
    )
    
    # Créer une demande
    demande = Demande.objects.create(
        title='Test Simple',
        description='Test simple des pièces jointes',
        commune=commune,
        theme=theme,
        created_by=admin_user,
        status='submitted'
    )
    
    print(f"✅ Demande créée: {demande.title} (ID: {demande.id})")
    
    # Créer une pièce jointe
    test_content = b"Contenu de test simple"
    test_file = SimpleUploadedFile(
        "test_simple.pdf",
        test_content,
        content_type="application/pdf"
    )
    
    piece = PieceJointe.objects.create(
        demande=demande,
        file=test_file,
        original_filename="test_simple.pdf",
        uploaded_by=admin_user,
        description="Test simple"
    )
    
    print(f"✅ Pièce jointe créée: {piece.original_filename}")
    
    # Tester la vue
    client = Client()
    client.force_login(admin_user)
    
    response = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
    print(f"✅ Status: {response.status_code}")
    
    if response.status_code == 200:
        content = response.content.decode()
        
        # Vérifier le contexte
        if response.context:
            print(f"✅ Contexte: {list(response.context.keys())}")
            if 'pieces_jointes' in response.context:
                pieces = response.context['pieces_jointes']
                print(f"✅ Pièces jointes dans le contexte: {pieces.count()}")
            else:
                print("❌ Pas de pieces_jointes dans le contexte")
        else:
            print("❌ Pas de contexte")
        
        # Vérifier le HTML
        if 'test_simple.pdf' in content:
            print("✅ Fichier trouvé dans le HTML")
        else:
            print("❌ Fichier non trouvé dans le HTML")
        
        # Vérifier le message "Aucun fichier joint"
        if 'Aucun fichier joint' in content:
            print("⚠️  Message 'Aucun fichier joint' trouvé (problème)")
        else:
            print("✅ Pas de message 'Aucun fichier joint'")
        
        # Afficher un extrait du HTML autour des pièces jointes
        if 'Pièces jointes' in content:
            start = content.find('Pièces jointes')
            end = start + 500
            html_extract = content[start:end]
            print(f"✅ Extrait HTML autour de 'Pièces jointes':")
            print(html_extract)
        else:
            print("❌ Section 'Pièces jointes' non trouvée")
    
    # Nettoyer
    piece.delete()
    demande.delete()
    admin_user.delete()
    
    print("\n🎉 Test simple terminé !")

if __name__ == '__main__':
    test_simple()

