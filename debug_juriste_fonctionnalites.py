#!/usr/bin/env python
"""
Script de diagnostic pour les fonctionnalités des juristes
Vérifie les pièces jointes et les réponses juridiques
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from interventions.models import Demande, PieceJointe, User

def debug_juriste_fonctionnalites():
    """Diagnostiquer les problèmes des juristes"""
    
    print("🔍 DIAGNOSTIC DES FONCTIONNALITÉS JURISTES")
    print("=" * 50)
    
    # 1. Vérifier les utilisateurs juristes
    juristes = User.objects.filter(role='jurist')
    print(f"\n📋 Juristes trouvés : {juristes.count()}")
    for juriste in juristes:
        print(f"  - {juriste.get_full_name()} ({juriste.username})")
    
    # 2. Vérifier les demandes
    demandes = Demande.objects.all()
    print(f"\n📄 Demandes totales : {demandes.count()}")
    
    for demande in demandes:
        print(f"\n🔍 Demande #{demande.id} : {demande.title}")
        print(f"  - Statut : {demande.get_status_display()}")
        print(f"  - Créée par : {demande.created_by.get_full_name()}")
        print(f"  - Assignée à : {demande.assigned_to.get_full_name() if demande.assigned_to else 'Non assignée'}")
        
        # Pièces jointes
        pieces_jointes = demande.pieces_jointes.all()
        print(f"  - Pièces jointes : {pieces_jointes.count()}")
        for piece in pieces_jointes:
            print(f"    * {piece.original_filename} (uploadé par {piece.uploaded_by.get_full_name()})")
        
        # Réponse juridique
        if demande.response:
            print(f"  - Réponse juridique : OUI ({len(demande.response)} caractères)")
        else:
            print(f"  - Réponse juridique : NON")
    
    # 3. Vérifier les permissions pour un juriste
    if juristes.exists():
        juriste = juristes.first()
        print(f"\n🔐 Test des permissions pour {juriste.get_full_name()}")
        
        for demande in demandes:
            can_view = demande.can_be_responded_by(juriste)
            print(f"  - Demande #{demande.id} : peut répondre = {can_view}")
    
    # 4. Vérifier les pièces jointes orphelines
    pieces_orphelines = PieceJointe.objects.filter(demande__isnull=True)
    print(f"\n⚠️  Pièces jointes orphelines : {pieces_orphelines.count()}")
    
    # 5. Vérifier les demandes sans pièces jointes
    demandes_sans_pieces = demandes.filter(pieces_jointes__isnull=True)
    print(f"\n📁 Demandes sans pièces jointes : {demandes_sans_pieces.count()}")
    for demande in demandes_sans_pieces:
        print(f"  - Demande #{demande.id} : {demande.title}")

if __name__ == '__main__':
    debug_juriste_fonctionnalites()
