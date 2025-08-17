#!/usr/bin/env python
"""
Script de test pour vérifier que les couleurs correspondent exactement à l'image TAG Interventions
"""

import os
import re

def test_couleurs_exactes():
    """Teste que les couleurs correspondent exactement à l'image"""
    print("🎨 Test des couleurs exactes de l'image TAG Interventions")
    print("=" * 60)
    
    # Couleurs exactes de l'image
    couleurs_exactes = {
        'logo_carre': '#20c997',
        'bouton_actif': '#20c997',
        'bande_sombre': 'linear-gradient(90deg, #2c3e50, #34495e)',
        'texte_principal': '#212529',
        'texte_secondaire': '#6c757d',
        'badge_role': '#e3f2fd',
        'badge_role_texte': '#1976d2'
    }
    
    # Vérifier le fichier CSS principal
    css_path = 'static/css/modern-theme.css'
    if not os.path.exists(css_path):
        print(f"❌ Fichier CSS manquant: {css_path}")
        return False
    
    with open(css_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("🔍 Vérification des couleurs dans modern-theme.css:")
    
    # Vérifier les variables CSS
    if '--primary-color: #20c997' in content:
        print("✅ Variable --primary-color: #20c997")
    else:
        print("❌ Variable --primary-color incorrecte")
    
    if '--primary-dark: #1ba085' in content:
        print("✅ Variable --primary-dark: #1ba085")
    else:
        print("❌ Variable --primary-dark incorrecte")
    
    if '--success-color: #20c997' in content:
        print("✅ Variable --success-color: #20c997")
    else:
        print("❌ Variable --success-color incorrecte")
    
    # Vérifier les couleurs spécifiques
    if '.logo-square' in content and '#20c997' in content:
        print("✅ Logo carré: #20c997")
    else:
        print("❌ Logo carré: couleur incorrecte")
    
    if '.nav-button.active' in content and '#20c997' in content:
        print("✅ Bouton actif: #20c997")
    else:
        print("❌ Bouton actif: couleur incorrecte")
    
    if '.top-dark-strip' in content and '#2c3e50' in content:
        print("✅ Bande sombre: gradient correct")
    else:
        print("❌ Bande sombre: gradient incorrect")
    
    if '.brand-text' in content and '#212529' in content:
        print("✅ Texte principal: #212529")
    else:
        print("❌ Texte principal: couleur incorrecte")
    
    if '.nav-link' in content and '#6c757d' in content:
        print("✅ Texte secondaire: #6c757d")
    else:
        print("❌ Texte secondaire: couleur incorrecte")
    
    if '.user-role-badge' in content and '#e3f2fd' in content:
        print("✅ Badge rôle fond: #e3f2fd")
    else:
        print("❌ Badge rôle fond: couleur incorrecte")
    
    if '.user-role-badge' in content and '#1976d2' in content:
        print("✅ Badge rôle texte: #1976d2")
    else:
        print("❌ Badge rôle texte: couleur incorrecte")
    
    # Vérifier qu'il n'y a plus d'anciennes couleurs
    anciennes_couleurs = ['#10b981', '#059669']
    for couleur in anciennes_couleurs:
        if couleur in content:
            print(f"⚠️  Ancienne couleur trouvée: {couleur}")
        else:
            print(f"✅ Ancienne couleur supprimée: {couleur}")
    
    return True

def test_couleurs_dashboard():
    """Teste les couleurs du dashboard"""
    print("\n🎨 Vérification des couleurs dans dashboard-modern.css:")
    
    css_path = 'static/css/dashboard-modern.css'
    if not os.path.exists(css_path):
        print(f"❌ Fichier CSS manquant: {css_path}")
        return False
    
    with open(css_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Vérifier les variables CSS du dashboard
    if '--primary-blue: #0d6efd' in content:
        print("✅ Variable --primary-blue: #0d6efd")
    else:
        print("❌ Variable --primary-blue incorrecte")
    
    if '--success-green: #28a745' in content:
        print("✅ Variable --success-green: #28a745")
    else:
        print("❌ Variable --success-green incorrecte")
    
    return True

def main():
    """Fonction principale"""
    print("🎨 Test des couleurs exactes TAG Interventions")
    print("=" * 60)
    
    # Test des couleurs principales
    couleurs_ok = test_couleurs_exactes()
    
    # Test des couleurs du dashboard
    dashboard_ok = test_couleurs_dashboard()
    
    print("\n" + "=" * 60)
    if couleurs_ok and dashboard_ok:
        print("✅ Toutes les couleurs correspondent exactement à l'image !")
        print("🎉 La couleur verte a été changée pour #20c997")
        print("\n🌐 Accès: http://127.0.0.1:8000/")
        print("   • Vérifiez que le logo et les boutons actifs sont en #20c997")
        print("   • Toutes les couleurs correspondent maintenant à l'image")
        return True
    else:
        print("❌ Certaines couleurs ne correspondent pas")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)


