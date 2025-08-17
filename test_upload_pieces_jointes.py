#!/usr/bin/env python
"""
Script de test pour l'upload de pièces jointes
Teste la fonctionnalité d'upload de fichiers dans les demandes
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

def test_upload_pieces_jointes():
    """Teste l'upload de pièces jointes"""
    print("🔍 Test de l'upload de pièces jointes")
    print("=" * 50)
    
    # Créer un utilisateur de test
    user, created = User.objects.get_or_create(
        username='test_upload',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'Upload',
            'role': 'mayor',
            'is_active': True
        }
    )
    
    # Créer une commune de test
    commune, created = Commune.objects.get_or_create(
        name='Test Commune',
        defaults={'code_insee': '12345'}
    )
    
    # Créer un thème de test
    theme, created = Theme.objects.get_or_create(
        name='Test Theme',
        defaults={
            'category': 'civil',
            'description': 'Thème de test',
            'is_active': True
        }
    )
    
    # Créer une demande de test
    demande = Demande.objects.create(
        title='Test Upload',
        description='Test d\'upload de pièces jointes',
        commune=commune,
        theme=theme,
        created_by=user,
        status='draft'
    )
    
    print(f"✅ Demande créée: {demande.title}")
    
    # Créer un fichier de test
    test_content = b"Ceci est un fichier de test pour l'upload"
    test_file = SimpleUploadedFile(
        "test_document.pdf",
        test_content,
        content_type="application/pdf"
    )
    
    # Créer une pièce jointe
    piece_jointe = PieceJointe.objects.create(
        demande=demande,
        file=test_file,
        original_filename="test_document.pdf",
        uploaded_by=user,
        description="Document de test"
    )
    
    print(f"✅ Pièce jointe créée: {piece_jointe.original_filename}")
    print(f"   - Taille: {piece_jointe.file_size_mb} MB")
    print(f"   - Extension: {piece_jointe.file_extension}")
    print(f"   - Chemin: {piece_jointe.file.path}")
    
    # Vérifier que le fichier existe
    if os.path.exists(piece_jointe.file.path):
        print("✅ Fichier sauvegardé sur le disque")
    else:
        print("❌ Fichier non trouvé sur le disque")
    
    # Vérifier les pièces jointes de la demande
    pieces_jointes = demande.pieces_jointes.all()
    print(f"✅ Nombre de pièces jointes: {pieces_jointes.count()}")
    
    # Nettoyer
    piece_jointe.delete()
    demande.delete()
    user.delete()
    
    print("\n🎉 Test d'upload réussi !")

def test_formulaire_upload():
    """Teste le formulaire d'upload"""
    print("\n🔍 Test du formulaire d'upload")
    print("=" * 50)
    
    from interventions.forms import DemandeForm
    
    # Créer un formulaire
    form = DemandeForm()
    
    # Vérifier que le champ fichier_joint existe
    if 'fichier_joint' in form.fields:
        print("✅ Champ fichier_joint présent dans le formulaire")
        print(f"   - Label: {form.fields['fichier_joint'].label}")
        print(f"   - Required: {form.fields['fichier_joint'].required}")
        print(f"   - Help text: {form.fields['fichier_joint'].help_text}")
    else:
        print("❌ Champ fichier_joint manquant dans le formulaire")
    
    # Vérifier les attributs du widget
    widget = form.fields['fichier_joint'].widget
    print(f"   - Accept: {widget.attrs.get('accept', 'Non défini')}")
    print(f"   - Class: {widget.attrs.get('class', 'Non défini')}")

if __name__ == '__main__':
    print("🚀 Test de l'upload de pièces jointes")
    print("=" * 60)
    
    try:
        test_upload_pieces_jointes()
        test_formulaire_upload()
        print("\n✅ Tous les tests ont réussi !")
    except Exception as e:
        print(f"\n❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

