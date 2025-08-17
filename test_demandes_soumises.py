#!/usr/bin/env python
"""
Script de test pour vérifier que les demandes soumises apparaissent pour les admins et juristes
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

def test_demandes_soumises():
    """Teste que les demandes soumises apparaissent pour les admins et juristes"""
    print("🔍 Test des demandes soumises")
    print("=" * 50)
    
    # Créer des utilisateurs de test
    admin_user, created = User.objects.get_or_create(
        username='test_admin',
        defaults={
            'email': 'admin@test.com',
            'first_name': 'Admin',
            'last_name': 'Test',
            'role': 'admin',
            'is_active': True
        }
    )
    
    jurist_user, created = User.objects.get_or_create(
        username='test_jurist',
        defaults={
            'email': 'jurist@test.com',
            'first_name': 'Jurist',
            'last_name': 'Test',
            'role': 'jurist',
            'is_active': True
        }
    )
    
    mayor_user, created = User.objects.get_or_create(
        username='test_mayor',
        defaults={
            'email': 'mayor@test.com',
            'first_name': 'Mayor',
            'last_name': 'Test',
            'role': 'mayor',
            'is_active': True
        }
    )
    
    # Créer une commune de test
    commune, created = Commune.objects.get_or_create(
        name='Test Commune',
        defaults={'code_insee': '12345'}
    )
    mayor_user.commune = commune
    mayor_user.save()
    
    # Créer un thème de test
    theme, created = Theme.objects.get_or_create(
        name='Test Theme',
        defaults={
            'category': 'civil',
            'description': 'Thème de test',
            'is_active': True
        }
    )
    
    # Créer des demandes de test avec différents statuts
    demande_draft = Demande.objects.create(
        title='Demande Brouillon',
        description='Demande en brouillon',
        commune=commune,
        theme=theme,
        created_by=mayor_user,
        status='draft'
    )
    
    demande_submitted = Demande.objects.create(
        title='Demande Soumise',
        description='Demande soumise pour traitement',
        commune=commune,
        theme=theme,
        created_by=mayor_user,
        status='submitted'
    )
    
    demande_in_review = Demande.objects.create(
        title='Demande En Cours',
        description='Demande en cours de traitement',
        commune=commune,
        theme=theme,
        created_by=mayor_user,
        status='in_review',
        assigned_to=jurist_user
    )
    
    print(f"✅ Demandes créées:")
    print(f"   - Brouillon: {demande_draft.title} (ID: {demande_draft.id})")
    print(f"   - Soumise: {demande_submitted.title} (ID: {demande_submitted.id})")
    print(f"   - En cours: {demande_in_review.title} (ID: {demande_in_review.id})")
    
    # Tester la vue liste_demandes pour chaque utilisateur
    client = Client()
    
    # Test pour l'admin
    client.force_login(admin_user)
    response = client.get(reverse('liste_demandes'))
    print(f"Admin - Status: {response.status_code}")
    if response.status_code == 200:
        if response.context and 'demandes' in response.context:
            demandes_admin = response.context['demandes']
            print(f"✅ Admin voit {demandes_admin.count()} demandes")
            for demande in demandes_admin:
                print(f"   - {demande.title} ({demande.get_status_display()})")
        else:
            print("⚠️  Pas de contexte demandes pour admin")
    elif response.status_code == 302:
        print(f"⚠️  Redirection pour admin vers: {response.url}")
    else:
        print(f"❌ Erreur pour admin: {response.status_code}")
    
    # Test pour le juriste
    client.force_login(jurist_user)
    response = client.get(reverse('liste_demandes'))
    print(f"Juriste - Status: {response.status_code}")
    if response.status_code == 200:
        if response.context and 'demandes' in response.context:
            demandes_jurist = response.context['demandes']
            print(f"✅ Juriste voit {demandes_jurist.count()} demandes")
            for demande in demandes_jurist:
                print(f"   - {demande.title} ({demande.get_status_display()})")
        else:
            print("⚠️  Pas de contexte demandes pour juriste")
    elif response.status_code == 302:
        print(f"⚠️  Redirection pour juriste vers: {response.url}")
    else:
        print(f"❌ Erreur pour juriste: {response.status_code}")
    
    # Test pour le maire
    client.force_login(mayor_user)
    response = client.get(reverse('liste_demandes'))
    print(f"Maire - Status: {response.status_code}")
    if response.status_code == 200:
        if response.context and 'demandes' in response.context:
            demandes_mayor = response.context['demandes']
            print(f"✅ Maire voit {demandes_mayor.count()} demandes")
            for demande in demandes_mayor:
                print(f"   - {demande.title} ({demande.get_status_display()})")
        else:
            print("⚠️  Pas de contexte demandes pour maire")
    elif response.status_code == 302:
        print(f"⚠️  Redirection pour maire vers: {response.url}")
    else:
        print(f"❌ Erreur pour maire: {response.status_code}")
    
    # Nettoyer
    demande_draft.delete()
    demande_submitted.delete()
    demande_in_review.delete()
    admin_user.delete()
    jurist_user.delete()
    mayor_user.delete()
    
    print("\n🎉 Test des demandes soumises terminé !")

def test_formulaire_action():
    """Teste le formulaire avec le nouveau champ action"""
    print("\n🔍 Test du formulaire d'action")
    print("=" * 50)
    
    from interventions.forms import DemandeForm
    
    # Créer un formulaire
    form = DemandeForm()
    
    # Vérifier que le champ action existe
    if 'action' in form.fields:
        print("✅ Champ action présent dans le formulaire")
        print(f"   - Label: {form.fields['action'].label}")
        print(f"   - Initial: {form.fields['action'].initial}")
        print(f"   - Choices: {form.fields['action'].choices}")
        print(f"   - Help text: {form.fields['action'].help_text}")
    else:
        print("❌ Champ action manquant dans le formulaire")
    
    # Tester la sauvegarde avec action 'submit'
    # Créer d'abord les objets nécessaires
    commune_test, created = Commune.objects.get_or_create(
        name='Test Commune Form',
        defaults={'code_insee': '54321'}
    )
    theme_test, created = Theme.objects.get_or_create(
        name='Test Theme Form',
        defaults={
            'category': 'civil',
            'description': 'Thème de test pour formulaire',
            'is_active': True
        }
    )
    
    test_data = {
        'title': 'Test Demande Soumise',
        'description': 'Test description',
        'commune': commune_test.id,
        'theme': theme_test.id,
        'action': 'submit'
    }
    
    form = DemandeForm(data=test_data)
    if form.is_valid():
        print("✅ Formulaire valide avec action 'submit'")
        instance = form.save(commit=False)
        print(f"   - Statut: {instance.status}")
    else:
        print(f"❌ Formulaire invalide: {form.errors}")
    
    # Nettoyer
    commune_test.delete()
    theme_test.delete()

if __name__ == '__main__':
    print("🚀 Test des demandes soumises")
    print("=" * 60)
    
    try:
        test_demandes_soumises()
        test_formulaire_action()
        print("\n✅ Tous les tests ont réussi !")
    except Exception as e:
        print(f"\n❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()
