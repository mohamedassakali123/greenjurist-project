#!/usr/bin/env python
"""
Test final de vérification des pièces jointes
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

def test_final_verification():
    """Test final de vérification"""
    print("🔍 Test final de vérification des pièces jointes")
    print("=" * 60)
    
    # Créer un utilisateur admin
    admin_user, created = User.objects.get_or_create(
        username='final_test_admin',
        defaults={
            'email': 'final@test.com',
            'first_name': 'Final',
            'last_name': 'Test',
            'role': 'admin',
            'is_active': True
        }
    )
    
    # Créer une commune
    commune, created = Commune.objects.get_or_create(
        name='Final Test Commune',
        defaults={'code_insee': '44444'}
    )
    
    # Créer un thème
    theme, created = Theme.objects.get_or_create(
        name='Final Test Theme',
        defaults={
            'category': 'civil',
            'description': 'Thème de test final',
            'is_active': True
        }
    )
    
    # Créer une demande
    demande = Demande.objects.create(
        title='Test Final - Pièces Jointes',
        description='Test final pour vérifier l\'affichage des pièces jointes',
        commune=commune,
        theme=theme,
        created_by=admin_user,
        status='submitted'
    )
    
    print(f"✅ Demande créée: {demande.title} (ID: {demande.id})")
    
    # Créer plusieurs pièces jointes
    files_to_create = [
        ("document_final.pdf", b"Contenu du document PDF final"),
        ("image_final.jpg", b"Contenu de l'image finale"),
        ("rapport_final.docx", b"Contenu du rapport final")
    ]
    
    created_pieces = []
    for filename, content in files_to_create:
        test_file = SimpleUploadedFile(
            filename,
            content,
            content_type="application/octet-stream"
        )
        
        piece = PieceJointe.objects.create(
            demande=demande,
            file=test_file,
            original_filename=filename,
            uploaded_by=admin_user,
            description=f"Fichier de test final: {filename}"
        )
        created_pieces.append(piece)
        print(f"✅ Pièce jointe créée: {filename}")
    
    # Vérifier la relation
    pieces_from_demande = demande.pieces_jointes.all()
    print(f"✅ Total pièces jointes: {pieces_from_demande.count()}")
    
    # Tester l'affichage
    client = Client()
    client.force_login(admin_user)
    
    response = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
    print(f"✅ Status de la page: {response.status_code}")
    
    if response.status_code == 200:
        content = response.content.decode()
        
        # Vérifier chaque fichier
        all_files_found = True
        for filename, _ in files_to_create:
            if filename in content:
                print(f"✅ {filename} trouvé dans le HTML")
            else:
                print(f"❌ {filename} NON trouvé dans le HTML")
                all_files_found = False
        
        # Vérifier le message "Aucun fichier joint"
        if 'Aucun fichier joint' in content:
            print("⚠️  Message 'Aucun fichier joint' trouvé (problème)")
        else:
            print("✅ Pas de message 'Aucun fichier joint'")
        
        # Afficher l'URL pour test manuel
        print(f"\n🌐 **URL pour test manuel :**")
        print(f"   Page de détail: http://localhost:8000/demandes/{demande.id}/")
        print(f"   Utilisateur: {admin_user.username}")
        print(f"   Rôle: {admin_user.role}")
        
        if all_files_found:
            print(f"\n🎉 **SUCCÈS !** Tous les fichiers sont affichés correctement.")
            print(f"   Si vous ne les voyez pas dans le navigateur, videz le cache (Ctrl+F5)")
        else:
            print(f"\n⚠️  **ATTENTION !** Certains fichiers ne sont pas affichés.")
    
    # Nettoyer
    for piece in created_pieces:
        piece.delete()
    demande.delete()
    admin_user.delete()
    
    print(f"\n🎉 Test final terminé !")

if __name__ == '__main__':
    test_final_verification()

