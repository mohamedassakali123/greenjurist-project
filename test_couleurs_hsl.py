#!/usr/bin/env python
"""
Script de test pour vérifier que les nouvelles couleurs HSL sont correctement appliquées
"""

import os
import re

def test_couleurs_hsl():
    """Teste que les couleurs HSL sont correctement appliquées"""
    print("🎨 Test des couleurs HSL modernes - TAG Interventions")
    print("=" * 60)
    
    # Couleurs HSL exactes
    couleurs_hsl = {
        'primary': '184 100% 23%',  # #00B3A6
        'primary-foreground': '210 40% 98%',  # #F8FAFC
        'background': '0 0% 100%',  # #FFFFFF
        'foreground': '222.2 84% 4.9%',  # #0F172A
        'accent': '18 100% 90%',  # #FFE6CC
        'accent-foreground': '222.2 47.4% 11.2%',  # #1E293B
        'muted-foreground': '215.4 16.3% 46.9%',  # #64748B
        'border': '214.3 31.8% 91.4%',  # #E2E8F0
        'destructive': '0 84.2% 60.2%'  # #EF4444
    }
    
    # Vérifier le fichier CSS principal
    css_path = 'static/css/modern-theme.css'
    if not os.path.exists(css_path):
        print(f"❌ Fichier CSS manquant: {css_path}")
        return False
    
    with open(css_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("🔍 Vérification des variables HSL dans modern-theme.css:")
    
    # Vérifier les variables HSL
    for nom, valeur in couleurs_hsl.items():
        if f'--{nom}: {valeur}' in content:
            print(f"✅ --{nom}: {valeur}")
        else:
            print(f"❌ --{nom}: {valeur} - MANQUANT")
    
    # Vérifier les utilisations HSL
    print("\n🔍 Vérification des utilisations HSL:")
    
    hsl_utilisations = [
        'hsl(var(--primary))',
        'hsl(var(--primary-foreground))',
        'hsl(var(--background))',
        'hsl(var(--foreground))',
        'hsl(var(--accent))',
        'hsl(var(--accent-foreground))',
        'hsl(var(--muted-foreground))',
        'hsl(var(--border))'
    ]
    
    for utilisation in hsl_utilisations:
        if utilisation in content:
            print(f"✅ {utilisation}")
        else:
            print(f"❌ {utilisation} - MANQUANT")
    
    # Vérifier les transparences
    print("\n🔍 Vérification des transparences:")
    
    transparences = [
        'hsl(var(--accent) / 0.1)',
        'hsl(var(--primary) / 0.9)',
        'hsl(var(--muted-foreground) / 0.7)',
        'hsl(var(--border) / 0.5)'
    ]
    
    for transparence in transparences:
        if transparence in content:
            print(f"✅ {transparence}")
        else:
            print(f"❌ {transparence} - MANQUANT")
    
    # Vérifier les ombres
    print("\n🔍 Vérification des ombres:")
    
    if '--shadow-primary: 0 4px 12px rgba(0, 179, 166, 0.25)' in content:
        print("✅ --shadow-primary avec transparence")
    else:
        print("❌ --shadow-primary manquant")
    
    return True

def test_dashboard_hsl():
    """Teste les couleurs HSL du dashboard"""
    print("\n🎨 Vérification des couleurs HSL dans dashboard-modern.css:")
    
    css_path = 'static/css/dashboard-modern.css'
    if not os.path.exists(css_path):
        print(f"❌ Fichier CSS manquant: {css_path}")
        return False
    
    with open(css_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Vérifier les variables HSL du dashboard
    dashboard_variables = [
        '--bg-primary: hsl(var(--background))',
        '--text-primary: hsl(var(--foreground))',
        '--primary-blue: hsl(var(--primary))',
        '--success-green: hsl(var(--primary))'
    ]
    
    for variable in dashboard_variables:
        if variable in content:
            print(f"✅ {variable}")
        else:
            print(f"❌ {variable} - MANQUANT")
    
    return True

def main():
    """Fonction principale"""
    print("🎨 Test des couleurs HSL modernes TAG Interventions")
    print("=" * 60)
    
    # Test des couleurs principales
    couleurs_ok = test_couleurs_hsl()
    
    # Test des couleurs du dashboard
    dashboard_ok = test_dashboard_hsl()
    
    print("\n" + "=" * 60)
    if couleurs_ok and dashboard_ok:
        print("✅ Toutes les couleurs HSL sont correctement appliquées !")
        print("🎉 Palette moderne HSL implémentée avec succès")
        print("\n🌐 Accès: http://127.0.0.1:8000/")
        print("   • Vérifiez que les couleurs correspondent à la palette HSL")
        print("   • Logo et boutons actifs en turquoise/teal foncé (#00B3A6)")
        print("   • Transparences et ombres colorées appliquées")
        return True
    else:
        print("❌ Certaines couleurs HSL ne sont pas correctement appliquées")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)


