#!/usr/bin/env python
"""
Script pour tester le dashboard du maire
Vérifie que les demandes récentes s'affichent correctement
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import Demande, User

def test_dashboard_maire():
    """Tester le dashboard du maire"""
    
    print("🔍 TEST DU DASHBOARD MAIRE")
    print("=" * 50)
    
    # Récupérer un maire
    maire = User.objects.filter(role='mayor').first()
    if not maire:
        print("❌ Aucun maire trouvé !")
        return
    
    print(f"👨‍💼 Maire testé : {maire.get_full_name()} ({maire.username})")
    print(f"🏛️  Commune : {maire.commune.name if maire.commune else 'Aucune'}")
    
    # Simuler la logique du dashboard
    if maire.commune:
        demandes_commune = Demande.objects.filter(
            commune=maire.commune
        ).select_related('theme', 'created_by')
        
        print(f"\n📊 STATISTIQUES :")
        print(f"  - Total demandes : {demandes_commune.count()}")
        print(f"  - En attente : {demandes_commune.filter(status='submitted').count()}")
        print(f"  - Terminées : {demandes_commune.filter(status='completed').count()}")
        
        # Demandes récentes (comme dans la vue)
        demandes_recentes = demandes_commune.order_by('-created_at')[:5]
        
        print(f"\n📄 DEMANDES RÉCENTES ({demandes_recentes.count()} trouvées) :")
        if demandes_recentes:
            for demande in demandes_recentes:
                print(f"  - Demande #{demande.id} : {demande.title}")
                print(f"    Statut : {demande.get_status_display()}")
                print(f"    Créée le : {demande.created_at.strftime('%d/%m/%Y')}")
                print(f"    Par : {demande.created_by.get_full_name()}")
                print()
        else:
            print("  ❌ Aucune demande récente trouvée !")
            
            # Vérifier toutes les demandes de la commune
            print(f"\n🔍 TOUTES LES DEMANDES DE LA COMMUNE :")
            for demande in demandes_commune:
                print(f"  - Demande #{demande.id} : {demande.title} (Statut: {demande.get_status_display()})")
    else:
        print("⚠️  Le maire n'a pas de commune assignée !")
    
    # Test avec un autre maire
    print(f"\n" + "="*50)
    print("🔍 TEST AVEC UN AUTRE MAIRE")
    
    autres_maires = User.objects.filter(role='mayor').exclude(id=maire.id)[:2]
    for autre_maire in autres_maires:
        print(f"\n👨‍💼 {autre_maire.get_full_name()} ({autre_maire.commune.name if autre_maire.commune else 'Aucune commune'})")
        
        if autre_maire.commune:
            demandes_autre = Demande.objects.filter(commune=autre_maire.commune)
            demandes_recentes_autre = demandes_autre.order_by('-created_at')[:5]
            
            print(f"  📊 Total demandes : {demandes_autre.count()}")
            print(f"  📄 Demandes récentes : {demandes_recentes_autre.count()}")
            
            for demande in demandes_recentes_autre:
                print(f"    - {demande.title} ({demande.get_status_display()})")

if __name__ == '__main__':
    test_dashboard_maire()
