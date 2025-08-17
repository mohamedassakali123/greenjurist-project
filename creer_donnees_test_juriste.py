#!/usr/bin/env python
"""
Script pour créer des données de test pour les juristes
Ajoute des pièces jointes et des réponses juridiques
"""

import os
import sys
import django
from django.utils import timezone

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import Demande, PieceJointe, User

def creer_donnees_test_juriste():
    """Créer des données de test pour les juristes"""
    
    print("🔧 CRÉATION DE DONNÉES DE TEST POUR JURISTES")
    print("=" * 50)
    
    # Récupérer un juriste
    juriste = User.objects.filter(role='jurist').first()
    if not juriste:
        print("❌ Aucun juriste trouvé !")
        return
    
    print(f"👨‍💼 Juriste sélectionné : {juriste.get_full_name()}")
    
    # Récupérer les demandes soumises
    demandes_soumises = Demande.objects.filter(status='submitted')
    print(f"📄 Demandes soumises trouvées : {demandes_soumises.count()}")
    
    for demande in demandes_soumises:
        print(f"\n🔧 Traitement de la demande #{demande.id} : {demande.title}")
        
        # 1. Assigner la demande au juriste
        demande.assigned_to = juriste
        demande.status = 'in_review'  # Passer en cours de traitement
        demande.save()
        print(f"  ✅ Assignée à {juriste.get_full_name()}")
        
        # 2. Ajouter une réponse juridique
        demande.response = f"""Réponse juridique pour la demande "{demande.title}"

Analyse de la situation :
- La demande concerne {demande.theme.name if demande.theme else 'un thème général'}
- Commune concernée : {demande.commune.name if demande.commune else 'Non spécifiée'}

Recommandations :
1. Vérifier la conformité avec la réglementation en vigueur
2. Consulter les textes de loi applicables
3. Évaluer les risques juridiques potentiels

Conclusion :
Cette demande nécessite une analyse approfondie. Je recommande de procéder avec prudence et de respecter les procédures administratives en place.

Juriste : {juriste.get_full_name()}
Date : {timezone.now().strftime('%d/%m/%Y')}"""
        
        demande.response_date = timezone.now()
        demande.status = 'completed'  # Marquer comme terminée
        demande.save()
        print(f"  ✅ Réponse juridique ajoutée")
        
        # 3. Créer un fichier de test (simulation)
        # Note : On ne peut pas créer de vrais fichiers sans upload, mais on peut créer l'enregistrement
        piece_jointe = PieceJointe.objects.create(
            demande=demande,
            original_filename=f"document_{demande.id}.pdf",
            uploaded_by=demande.created_by,
            description=f"Document de référence pour la demande {demande.id}"
        )
        print(f"  ✅ Pièce jointe simulée créée : {piece_jointe.original_filename}")
    
    print(f"\n✅ Données de test créées avec succès !")
    print(f"📊 Résumé :")
    print(f"  - {demandes_soumises.count()} demandes traitées")
    print(f"  - Assignées au juriste : {juriste.get_full_name()}")
    print(f"  - Réponses juridiques ajoutées")
    print(f"  - Pièces jointes simulées créées")

if __name__ == '__main__':
    creer_donnees_test_juriste()
