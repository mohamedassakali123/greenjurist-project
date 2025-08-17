#!/usr/bin/env python
"""
Script de vérification des templates et CSS
Vérifie que tous les templates utilisent correctement le CSS unifié
"""

import os
import re
from pathlib import Path

def check_template_css_usage():
    """Vérifie que les templates utilisent correctement le CSS"""
    print("🔍 Vérification de l'utilisation du CSS dans les templates...")
    
    # Templates à vérifier
    dashboard_templates = [
        'templates/interventions/dashboard_admin_modern.html',
        'templates/interventions/dashboard_juriste_modern.html',
        'templates/interventions/dashboard_maire_modern.html',
        'templates/interventions/dashboard_secretaire_modern.html',
    ]
    
    issues = []
    
    for template_path in dashboard_templates:
        if not os.path.exists(template_path):
            issues.append(f"❌ Template manquant: {template_path}")
            continue
            
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Vérifier l'extension du template de base
        if '{% extends \'interventions/base.html\' %}' not in content:
            issues.append(f"❌ {template_path}: N'utilise pas le bon template de base")
            
        # Vérifier l'import du CSS
        if 'dashboard-modern.css' not in content:
            issues.append(f"❌ {template_path}: N'importe pas le CSS dashboard-modern.css")
            
        # Vérifier la structure HTML
        if 'dashboard-container' not in content:
            issues.append(f"❌ {template_path}: N'utilise pas la classe dashboard-container")
            
        # Vérifier les classes CSS
        required_classes = [
            'welcome-section',
            'stats-grid',
            'stat-card',
            'content-card',
            'actions-grid'
        ]
        
        for class_name in required_classes:
            if class_name not in content:
                issues.append(f"❌ {template_path}: Classe CSS manquante: {class_name}")
    
    # Vérifier que le fichier CSS existe
    css_path = 'static/css/dashboard-modern.css'
    if not os.path.exists(css_path):
        issues.append(f"❌ Fichier CSS manquant: {css_path}")
    else:
        print(f"✅ Fichier CSS trouvé: {css_path}")
        
        # Vérifier le contenu du CSS
        with open(css_path, 'r', encoding='utf-8') as f:
            css_content = f.read()
            
        # Vérifier les variables CSS
        if ':root' not in css_content:
            issues.append("❌ Variables CSS manquantes dans dashboard-modern.css")
            
        # Vérifier les classes principales
        css_classes = [
            '.dashboard-container',
            '.welcome-section',
            '.stats-grid',
            '.stat-card',
            '.content-card'
        ]
        
        for css_class in css_classes:
            if css_class not in css_content:
                issues.append(f"❌ Classe CSS manquante dans dashboard-modern.css: {css_class}")
    
    # Vérifier les vues
    views_path = 'interventions/views.py'
    if os.path.exists(views_path):
        with open(views_path, 'r', encoding='utf-8') as f:
            views_content = f.read()
            
        # Vérifier que les vues utilisent les bons templates
        view_template_mapping = {
            'dashboard_admin': 'dashboard_admin_modern.html',
            'dashboard_juriste': 'dashboard_juriste_modern.html',
            'dashboard_maire': 'dashboard_maire_modern.html',
            'dashboard_secretaire': 'dashboard_secretaire_modern.html'
        }
        
        for view_name, template_name in view_template_mapping.items():
            if f"'{template_name}'" not in views_content:
                issues.append(f"❌ Vue {view_name} n'utilise pas le template {template_name}")
    
    return issues

def check_static_files():
    """Vérifie que les fichiers statiques sont correctement configurés"""
    print("\n📁 Vérification des fichiers statiques...")
    
    issues = []
    
    # Vérifier la structure des dossiers
    static_dirs = [
        'static',
        'static/css',
        'static/js',
        'static/images'
    ]
    
    for static_dir in static_dirs:
        if not os.path.exists(static_dir):
            issues.append(f"❌ Dossier manquant: {static_dir}")
        else:
            print(f"✅ Dossier trouvé: {static_dir}")
    
    # Vérifier les fichiers CSS
    css_files = [
        'static/css/dashboard-modern.css',
        'static/css/modern-theme.css'
    ]
    
    for css_file in css_files:
        if not os.path.exists(css_file):
            issues.append(f"❌ Fichier CSS manquant: {css_file}")
        else:
            file_size = os.path.getsize(css_file)
            print(f"✅ Fichier CSS trouvé: {css_file} ({file_size} bytes)")
    
    return issues

def main():
    """Fonction principale"""
    print("🎨 Vérification de l'utilisation des templates et CSS")
    print("=" * 60)
    
    # Vérifier les templates
    template_issues = check_template_css_usage()
    
    # Vérifier les fichiers statiques
    static_issues = check_static_files()
    
    # Afficher les résultats
    all_issues = template_issues + static_issues
    
    if all_issues:
        print("\n❌ Problèmes détectés:")
        for issue in all_issues:
            print(f"  {issue}")
        print(f"\nTotal: {len(all_issues)} problème(s)")
        return False
    else:
        print("\n✅ Tous les templates utilisent correctement le CSS !")
        print("✅ Tous les fichiers statiques sont présents !")
        print("\n🎉 Configuration parfaite !")
        return True

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)


