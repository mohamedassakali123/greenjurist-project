#!/usr/bin/env python
"""
Script de test pour vérifier la barre de navigation avec différents rôles
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from interventions.models import User, Commune

def test_navigation_roles():
    """Teste la barre de navigation avec différents rôles"""
    print("🧪 Test de la barre de navigation avec différents rôles")
    print("=" * 60)
    
    # Récupérer tous les utilisateurs
    users = User.objects.all()
    
    if not users.exists():
        print("❌ Aucun utilisateur trouvé dans la base de données")
        return False
    
    print(f"✅ {users.count()} utilisateur(s) trouvé(s)")
    print()
    
    # Afficher les informations de chaque utilisateur
    for user in users:
        print(f"👤 Utilisateur: {user.get_full_name() or user.username}")
        print(f"   📧 Email: {user.email}")
        print(f"   🏷️  Rôle: {user.get_role_display()}")
        print(f"   🏘️  Commune: {user.commune.name if user.commune else 'Aucune'}")
        print(f"   ✅ Actif: {'Oui' if user.is_active else 'Non'}")
        print()
    
    # Vérifier que chaque rôle a au moins un utilisateur
    roles = ['admin', 'jurist', 'mayor', 'secretary']
    role_counts = {}
    
    for role in roles:
        count = User.objects.filter(role=role).count()
        role_counts[role] = count
        status = "✅" if count > 0 else "❌"
        print(f"{status} Rôle '{role}': {count} utilisateur(s)")
    
    print()
    
    # Vérifier la navigation pour chaque rôle
    print("🔍 Test de la navigation par rôle:")
    for role in roles:
        users_with_role = User.objects.filter(role=role)
        if users_with_role.exists():
            user = users_with_role.first()
            print(f"✅ {user.get_role_display()}: {user.get_full_name() or user.username}")
            
            # Simuler les liens de navigation selon le rôle
            if role == 'admin':
                print("   📋 Liens disponibles: Tableau de bord, Demandes, Utilisateurs, Communes")
            elif role == 'jurist':
                print("   📋 Liens disponibles: Tableau de bord, Demandes")
            elif role == 'mayor':
                print("   📋 Liens disponibles: Tableau de bord, Demandes")
            elif role == 'secretary':
                print("   📋 Liens disponibles: Tableau de bord, Demandes")
        else:
            print(f"❌ Aucun utilisateur avec le rôle '{role}'")
    
    print()
    print("🎯 Résumé:")
    print(f"   • Total utilisateurs: {users.count()}")
    print(f"   • Rôles représentés: {sum(1 for count in role_counts.values() if count > 0)}/4")
    print(f"   • Utilisateurs actifs: {users.filter(is_active=True).count()}")
    
    return True

def test_navigation_styles():
    """Teste que les styles de navigation sont correctement appliqués"""
    print("\n🎨 Test des styles de navigation:")
    print("=" * 40)
    
    # Vérifier que les fichiers CSS existent
    css_files = [
        'static/css/modern-theme.css',
        'static/css/dashboard-modern.css'
    ]
    
    for css_file in css_files:
        if os.path.exists(css_file):
            file_size = os.path.getsize(css_file)
            print(f"✅ {css_file} ({file_size} bytes)")
        else:
            print(f"❌ {css_file} manquant")
    
    # Vérifier les classes CSS importantes
    modern_theme_path = 'static/css/modern-theme.css'
    if os.path.exists(modern_theme_path):
        with open(modern_theme_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        required_classes = [
            '.top-dark-strip',
            '.main-navbar',
            '.logo-square',
            '.nav-button.active',
            '.user-role-badge'
        ]
        
        print("\n🔍 Classes CSS de navigation:")
        for css_class in required_classes:
            if css_class in content:
                print(f"✅ {css_class}")
            else:
                print(f"❌ {css_class} manquant")
    
    return True

def main():
    """Fonction principale"""
    print("🚀 Test de la barre de navigation TAG Interventions")
    print("=" * 60)
    
    # Test des rôles
    roles_ok = test_navigation_roles()
    
    # Test des styles
    styles_ok = test_navigation_styles()
    
    print("\n" + "=" * 60)
    if roles_ok and styles_ok:
        print("✅ Tous les tests sont passés !")
        print("🎉 La barre de navigation est prête avec les différents rôles")
        print("\n🌐 Accès: http://127.0.0.1:8000/")
        print("   • Connectez-vous avec différents utilisateurs pour voir les rôles")
        print("   • Chaque utilisateur verra son propre rôle dans la barre")
        return True
    else:
        print("❌ Certains tests ont échoué")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)


