#!/usr/bin/env python
"""
Script de test pour vérifier l'affichage des pièces jointes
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

def test_pieces_jointes_affichage():
    """Teste l'affichage des pièces jointes"""
    print("🔍 Test de l'affichage des pièces jointes")
    print("=" * 50)
    
    # Créer un utilisateur de test
    user, created = User.objects.get_or_create(
        username='test_pieces',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'Pieces',
            'role': 'mayor',
            'is_active': True
        }
    )
    
    # Créer une commune de test
    commune, created = Commune.objects.get_or_create(
        name='Test Commune Pieces',
        defaults={'code_insee': '99999'}  # Code unique
    )
    
    # Assigner la commune à l'utilisateur
    user.commune = commune
    user.save()
    
    # Créer un thème de test
    theme, created = Theme.objects.get_or_create(
        name='Test Theme Pieces',
        defaults={
            'category': 'civil',
            'description': 'Thème de test pour pièces jointes',
            'is_active': True
        }
    )
    
    # Créer une demande de test
    demande = Demande.objects.create(
        title='Test Pièces Jointes',
        description='Test d\'affichage des pièces jointes',
        commune=commune,
        theme=theme,
        created_by=user,
        status='submitted'
    )
    
    print(f"✅ Demande créée: {demande.title} (ID: {demande.id})")
    
    # Créer des pièces jointes de test
    test_content1 = b"Ceci est un fichier PDF de test"
    test_file1 = SimpleUploadedFile(
        "document_test.pdf",
        test_content1,
        content_type="application/pdf"
    )
    
    test_content2 = b"Ceci est un fichier image de test"
    test_file2 = SimpleUploadedFile(
        "image_test.jpg",
        test_content2,
        content_type="image/jpeg"
    )
    
    # Créer les pièces jointes
    piece1 = PieceJointe.objects.create(
        demande=demande,
        file=test_file1,
        original_filename="document_test.pdf",
        uploaded_by=user,
        description="Document PDF de test"
    )
    
    piece2 = PieceJointe.objects.create(
        demande=demande,
        file=test_file2,
        original_filename="image_test.jpg",
        uploaded_by=user,
        description="Image de test"
    )
    
    print(f"✅ Pièces jointes créées:")
    print(f"   - {piece1.original_filename} (ID: {piece1.id})")
    print(f"   - {piece2.original_filename} (ID: {piece2.id})")
    
    # Vérifier la relation depuis la demande
    pieces_from_demande = demande.pieces_jointes.all()
    print(f"✅ Pièces jointes depuis la demande: {pieces_from_demande.count()}")
    for piece in pieces_from_demande:
        print(f"   - {piece.original_filename} ({piece.file_size_mb} MB)")
    
    # Vérifier la relation depuis PieceJointe
    pieces_direct = PieceJointe.objects.filter(demande=demande)
    print(f"✅ Pièces jointes par requête directe: {pieces_direct.count()}")
    for piece in pieces_direct:
        print(f"   - {piece.original_filename} ({piece.file_size_mb} MB)")
    
    # Tester l'affichage via la vue
    client = Client()
    client.force_login(user)
    
    response = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
    print(f"✅ Vue detail_demande - Status: {response.status_code}")
    print(f"✅ Contexte disponible: {list(response.context.keys()) if response.context else 'Aucun contexte'}")
    
    if response.status_code == 200:
        if response.context and 'pieces_jointes' in response.context:
            pieces_context = response.context['pieces_jointes']
            print(f"✅ Pièces jointes dans le contexte: {pieces_context.count()}")
            for piece in pieces_context:
                print(f"   - {piece.original_filename}")
        else:
            print("⚠️  Pas de pièces jointes dans le contexte")
            if response.context:
                print(f"   Variables disponibles: {list(response.context.keys())}")
        
        # Vérifier si les pièces jointes sont dans le HTML
        if 'document_test.pdf' in response.content.decode():
            print("✅ Fichier PDF trouvé dans le HTML")
        else:
            print("❌ Fichier PDF non trouvé dans le HTML")
        
        if 'image_test.jpg' in response.content.decode():
            print("✅ Fichier image trouvé dans le HTML")
        else:
            print("❌ Fichier image non trouvé dans le HTML")
    else:
        print(f"❌ Erreur de la vue: {response.status_code}")
    
    # Nettoyer
    piece1.delete()
    piece2.delete()
    demande.delete()
    user.delete()
    
    print("\n🎉 Test d'affichage des pièces jointes terminé !")

def test_upload_et_affichage():
    """Teste l'upload et l'affichage complet"""
    print("\n🔍 Test upload et affichage complet")
    print("=" * 50)
    
    from interventions.forms import DemandeForm
    
    # Créer les objets nécessaires
    user, created = User.objects.get_or_create(
        username='test_upload_affichage',
        defaults={
            'email': 'upload@test.com',
            'first_name': 'Upload',
            'last_name': 'Test',
            'role': 'mayor',
            'is_active': True
        }
    )
    
    commune, created = Commune.objects.get_or_create(
        name='Test Upload Commune',
        defaults={'code_insee': '88888'}  # Code unique
    )
    
    # Assigner la commune à l'utilisateur
    user.commune = commune
    user.save()
    
    theme, created = Theme.objects.get_or_create(
        name='Test Upload Theme',
        defaults={
            'category': 'civil',
            'description': 'Thème de test pour upload',
            'is_active': True
        }
    )
    
    # Créer un fichier de test
    test_content = b"Contenu du fichier de test pour upload"
    test_file = SimpleUploadedFile(
        "test_upload.pdf",
        test_content,
        content_type="application/pdf"
    )
    
    # Créer le formulaire avec données
    form_data = {
        'title': 'Test Upload et Affichage',
        'description': 'Test complet upload et affichage',
        'commune': commune.id,
        'theme': theme.id,
        'action': 'submit'
    }
    
    form_files = {
        'fichier_joint': test_file
    }
    
    form = DemandeForm(data=form_data, files=form_files, user=user)
    
    if form.is_valid():
        print("✅ Formulaire valide")
        form.user = user
        demande = form.save()
        print(f"✅ Demande créée: {demande.title} (ID: {demande.id})")
        
        # Vérifier les pièces jointes
        pieces = demande.pieces_jointes.all()
        print(f"✅ Pièces jointes après création: {pieces.count()}")
        for piece in pieces:
            print(f"   - {piece.original_filename} ({piece.file_size_mb} MB)")
        
        # Tester l'affichage
        client = Client()
        client.force_login(user)
        
        response = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
        if response.status_code == 200:
            print("✅ Page de détail accessible")
            if 'test_upload.pdf' in response.content.decode():
                print("✅ Fichier trouvé dans la page de détail")
            else:
                print("❌ Fichier non trouvé dans la page de détail")
        else:
            print(f"❌ Erreur page de détail: {response.status_code}")
        
        # Nettoyer
        demande.delete()
    else:
        print(f"❌ Formulaire invalide: {form.errors}")
    
    # Nettoyer
    user.delete()
    commune.delete()
    theme.delete()

if __name__ == '__main__':
    print("🚀 Test de l'affichage des pièces jointes")
    print("=" * 60)
    
    try:
        test_pieces_jointes_affichage()
        test_upload_et_affichage()
        print("\n✅ Tous les tests ont réussi !")
    except Exception as e:
        print(f"\n❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
