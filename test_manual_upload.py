#!/usr/bin/env python
"""
Script pour tester l'upload manuel via l'interface web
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

def test_manual_upload():
    """Test de l'upload manuel via l'interface web"""
    print("🔍 Test de l'upload manuel")
    print("=" * 50)
    
    # Créer un utilisateur maire
    user, created = User.objects.get_or_create(
        username='test_manual',
        defaults={
            'email': 'manual@test.com',
            'first_name': 'Manual',
            'last_name': 'Test',
            'role': 'mayor',
            'is_active': True
        }
    )
    
    # Créer une commune
    commune, created = Commune.objects.get_or_create(
        name='Manual Commune',
        defaults={'code_insee': '55555'}
    )
    
    # Assigner la commune à l'utilisateur
    user.commune = commune
    user.save()
    
    # Créer un thème
    theme, created = Theme.objects.get_or_create(
        name='Manual Theme',
        defaults={
            'category': 'civil',
            'description': 'Thème manuel',
            'is_active': True
        }
    )
    
    # Créer un fichier de test
    test_content = b"Contenu du fichier manuel de test"
    test_file = SimpleUploadedFile(
        "manuel_test.pdf",
        test_content,
        content_type="application/pdf"
    )
    
    # Simuler l'upload via le formulaire web
    client = Client()
    client.force_login(user)
    
    # Données du formulaire
    form_data = {
        'title': 'Test Upload Manuel',
        'description': 'Test d\'upload manuel via l\'interface web',
        'commune': commune.id,
        'theme': theme.id,
        'action': 'submit'
    }
    
    form_files = {
        'fichier_joint': test_file
    }
    
    # Soumettre le formulaire
    response = client.post(reverse('creer_demande'), data=form_data, files=form_files)
    print(f"✅ Status de création: {response.status_code}")
    
    if response.status_code == 302:  # Redirection après succès
        print("✅ Demande créée avec succès")
        
        # Récupérer l'ID de la demande depuis la redirection
        redirect_url = response.url
        demande_id = redirect_url.split('/')[-2]  # /demandes/{id}/
        print(f"✅ ID de la demande: {demande_id}")
        
        # Vérifier la demande créée
        try:
            demande = Demande.objects.get(id=demande_id)
            print(f"✅ Demande trouvée: {demande.title}")
            
            # Vérifier les pièces jointes
            pieces = demande.pieces_jointes.all()
            print(f"✅ Pièces jointes: {pieces.count()}")
            for piece in pieces:
                print(f"   - {piece.original_filename} ({piece.file_size_mb} MB)")
            
            # Tester l'affichage de la page de détail
            response_detail = client.get(reverse('detail_demande', kwargs={'demande_id': demande.id}))
            print(f"✅ Status page détail: {response_detail.status_code}")
            
            if response_detail.status_code == 200:
                content = response_detail.content.decode()
                
                if 'manuel_test.pdf' in content:
                    print("✅ Fichier trouvé dans la page de détail")
                else:
                    print("❌ Fichier non trouvé dans la page de détail")
                
                if 'Aucun fichier joint' in content:
                    print("⚠️  Message 'Aucun fichier joint' trouvé")
                else:
                    print("✅ Pas de message 'Aucun fichier joint'")
                
                # Afficher l'URL pour test manuel
                print(f"\n🌐 URL pour test manuel:")
                print(f"   Page de détail: http://localhost:8000/demandes/{demande.id}/")
                print(f"   Utilisateur: {user.username}")
                print(f"   Mot de passe: (utilisez un mot de passe existant)")
            
        except Demande.DoesNotExist:
            print("❌ Demande non trouvée")
    else:
        print(f"❌ Erreur lors de la création: {response.status_code}")
        if response.context and 'form' in response.context:
            print(f"   Erreurs du formulaire: {response.context['form'].errors}")
    
    # Nettoyer
    user.delete()
    
    print("\n🎉 Test manuel terminé !")

if __name__ == '__main__':
    test_manual_upload()

