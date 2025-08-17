#!/usr/bin/env python
"""
Script de debug pour diagnostiquer le problème des pièces jointes
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import User, Demande, PieceJointe, Commune, Theme

def debug_pieces_jointes():
    """Debug des pièces jointes"""
    print("🔍 Debug des pièces jointes")
    print("=" * 50)
    
    # Vérifier s'il y a des pièces jointes en base
    total_pieces = PieceJointe.objects.count()
    print(f"✅ Total pièces jointes en base: {total_pieces}")
    
    if total_pieces > 0:
        # Afficher les dernières pièces jointes
        pieces = PieceJointe.objects.all()[:5]
        for piece in pieces:
            print(f"   - {piece.original_filename} (Demande: {piece.demande.id})")
    
    # Vérifier s'il y a des demandes
    total_demandes = Demande.objects.count()
    print(f"✅ Total demandes en base: {total_demandes}")
    
    if total_demandes > 0:
        # Afficher les dernières demandes
        demandes = Demande.objects.all()[:5]
        for demande in demandes:
            pieces_count = demande.pieces_jointes.count()
            print(f"   - Demande {demande.id}: {demande.title} ({pieces_count} pièces jointes)")
    
    # Créer un test simple
    print("\n🔧 Création d'un test simple...")
    
    # Créer un utilisateur admin
    admin_user, created = User.objects.get_or_create(
        username='debug_admin',
        defaults={
            'email': 'debug@test.com',
            'first_name': 'Debug',
            'last_name': 'Admin',
            'role': 'admin',
            'is_active': True
        }
    )
    
    # Créer une commune
    commune, created = Commune.objects.get_or_create(
        name='Debug Commune',
        defaults={'code_insee': '66666'}
    )
    
    # Créer un thème
    theme, created = Theme.objects.get_or_create(
        name='Debug Theme',
        defaults={
            'category': 'civil',
            'description': 'Thème de debug',
            'is_active': True
        }
    )
    
    # Créer une demande
    demande = Demande.objects.create(
        title='Debug Test',
        description='Test de debug des pièces jointes',
        commune=commune,
        theme=theme,
        created_by=admin_user,
        status='submitted'
    )
    
    print(f"✅ Demande créée: {demande.id}")
    
    # Créer une pièce jointe
    from django.core.files.uploadedfile import SimpleUploadedFile
    
    test_content = b"Debug content"
    test_file = SimpleUploadedFile(
        "debug_test.pdf",
        test_content,
        content_type="application/pdf"
    )
    
    piece = PieceJointe.objects.create(
        demande=demande,
        file=test_file,
        original_filename="debug_test.pdf",
        uploaded_by=admin_user,
        description="Debug test"
    )
    
    print(f"✅ Pièce jointe créée: {piece.id}")
    
    # Vérifier la relation
    pieces_from_demande = demande.pieces_jointes.all()
    print(f"✅ Pièces jointes depuis la demande: {pieces_from_demande.count()}")
    
    # Tester la vue directement
    from django.test import Client
    from django.urls import reverse
    
    client = Client()
    client.force_login(admin_user)
    
    response = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
    print(f"✅ Status de la vue: {response.status_code}")
    
    if response.status_code == 200:
        print("✅ Vue accessible")
        
        # Vérifier le contexte
        if response.context:
            context_keys = list(response.context.keys())
            print(f"✅ Clés du contexte: {context_keys}")
            
            if 'pieces_jointes' in response.context:
                pieces_context = response.context['pieces_jointes']
                print(f"✅ Pièces jointes dans le contexte: {pieces_context.count()}")
                for p in pieces_context:
                    print(f"   - {p.original_filename}")
            else:
                print("❌ 'pieces_jointes' pas dans le contexte")
        else:
            print("❌ Pas de contexte")
        
        # Vérifier le contenu HTML
        content = response.content.decode()
        
        if 'debug_test.pdf' in content:
            print("✅ Fichier trouvé dans le HTML")
        else:
            print("❌ Fichier non trouvé dans le HTML")
        
        if 'Aucun fichier joint' in content:
            print("⚠️  Message 'Aucun fichier joint' trouvé")
        else:
            print("✅ Pas de message 'Aucun fichier joint'")
        
        # Chercher la section pièces jointes
        if 'Pièces jointes' in content:
            print("✅ Section 'Pièces jointes' trouvée")
            # Afficher un extrait
            start = content.find('Pièces jointes')
            end = min(start + 1000, len(content))
            extract = content[start:end]
            print("📄 Extrait HTML:")
            print(extract)
        else:
            print("❌ Section 'Pièces jointes' non trouvée")
    
    # Nettoyer
    piece.delete()
    demande.delete()
    admin_user.delete()
    
    print("\n🎉 Debug terminé !")

if __name__ == '__main__':
    debug_pieces_jointes()

