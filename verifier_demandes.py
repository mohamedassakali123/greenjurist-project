#!/usr/bin/env python
"""
Script simple pour vérifier les demandes et leur statut
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import Demande

def verifier_demandes():
    """Vérifie toutes les demandes et leur statut"""
    print("🔍 Vérification des demandes")
    print("=" * 50)
    
    # Statistiques
    total = Demande.objects.count()
    soumises = Demande.objects.filter(status='submitted').count()
    en_cours = Demande.objects.filter(status='in_review').count()
    terminees = Demande.objects.filter(status='completed').count()
    brouillons = Demande.objects.filter(status='draft').count()
    
    print(f"📊 Statistiques :")
    print(f"   • Total : {total}")
    print(f"   • Soumises : {soumises}")
    print(f"   • En cours : {en_cours}")
    print(f"   • Terminées : {terminees}")
    print(f"   • Brouillons : {brouillons}")
    
    print(f"\n📋 Liste des demandes :")
    for demande in Demande.objects.all():
        commune_nom = demande.commune.name if demande.commune else "Aucune commune"
        print(f"   #{demande.id}: {demande.title} - {demande.get_status_display()} - {commune_nom}")
    
    print(f"\n✅ Vérification terminée")

if __name__ == "__main__":
    verifier_demandes()


