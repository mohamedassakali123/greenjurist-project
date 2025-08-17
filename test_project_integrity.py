#!/usr/bin/env python
"""
Script de test pour vérifier l'intégrité du projet Django GestionJ
"""

import os
import sys
import django
from pathlib import Path

# Configuration Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'greenjurist_project.settings')
django.setup()

from django.test import TestCase, Client
from django.urls import reverse, NoReverseMatch
from django.contrib.auth import get_user_model
from django.conf import settings
from interventions.models import Demande, Commune, Theme, PieceJointe

User = get_user_model()

def test_settings():
    """Test de la configuration Django"""
    print("🔧 Test de la configuration Django...")
    
    # Test de la base de données
    assert settings.DATABASES['default']['ENGINE'] == 'django.db.backends.sqlite3', "Base de données SQLite non configurée"
    assert 'db.sqlite3' in str(settings.DATABASES['default']['NAME']), "Nom de base de données incorrect"
    
    # Test du modèle utilisateur personnalisé
    assert settings.AUTH_USER_MODEL == 'interventions.User', "Modèle utilisateur personnalisé non configuré"
    
    # Test des fichiers statiques
    assert 'static' in str(settings.STATICFILES_DIRS[0]), "Configuration des fichiers statiques incorrecte"
    assert settings.STATIC_URL == '/static/', "URL des fichiers statiques incorrecte"
    
    # Test des templates
    assert 'templates' in str(settings.TEMPLATES[0]['DIRS'][0]), "Configuration des templates incorrecte"
    
    # Test de l'authentification
    assert settings.LOGIN_REDIRECT_URL == 'home', "URL de redirection après connexion incorrecte"
    assert settings.LOGIN_URL == 'login', "URL de connexion incorrecte"
    assert settings.LOGOUT_REDIRECT_URL == 'login', "URL de redirection après déconnexion incorrecte"
    
    print("✅ Configuration Django correcte")
    return True


def test_urls():
    """Test des URLs"""
    print("\n🔗 Test des URLs...")
    
    # URLs principales
    urls_to_test = [
        'home',
        'login',
        'logout',
        'dashboard_admin',
        'dashboard_juriste',
        'dashboard_maire',
        'dashboard_secretaire',
        'liste_demandes',
        'creer_demande',
        'gestion_utilisateurs',
        'gestion_communes',
    ]
    
    for url_name in urls_to_test:
        try:
            reverse(url_name)
            print(f"✅ URL '{url_name}' accessible")
        except NoReverseMatch as e:
            print(f"❌ URL '{url_name}' non trouvée: {e}")
            return False
    
    return True


def test_models():
    """Test des modèles"""
    print("\n📊 Test des modèles...")
    
    # Test du modèle User
    try:
        user = User.objects.create_user(
            username='test_user',
            email='test@example.com',
            password='testpass123',
            role='jurist'
        )
        assert user.role == 'jurist', "Rôle utilisateur incorrect"
        print("✅ Modèle User fonctionnel")
        user.delete()
    except Exception as e:
        print(f"❌ Erreur modèle User: {e}")
        return False
    
    # Test du modèle Commune
    try:
        # Vérifier si une commune avec ce code existe déjà
        existing_commune = Commune.objects.filter(code_insee='12345').first()
        if existing_commune:
            existing_commune.delete()
        
        commune = Commune.objects.create(
            name='Test Commune',
            code_insee='12345'
        )
        assert commune.name == 'Test Commune', "Nom de commune incorrect"
        print("✅ Modèle Commune fonctionnel")
        commune.delete()
    except Exception as e:
        print(f"❌ Erreur modèle Commune: {e}")
        return False
    
    # Test du modèle Theme
    try:
        theme = Theme.objects.create(
            name='Test Theme',
            category='civil',
            description='Test description'
        )
        assert theme.name == 'Test Theme', "Nom de thème incorrect"
        print("✅ Modèle Theme fonctionnel")
        theme.delete()
    except Exception as e:
        print(f"❌ Erreur modèle Theme: {e}")
        return False
    
    return True


def test_views():
    """Test des vues principales"""
    print("\n👁️ Test des vues...")
    
    client = Client()
    
    # Test de la page d'accueil
    try:
        response = client.get(reverse('home'))
        assert response.status_code in [200, 302], f"Page d'accueil retourne {response.status_code}"
        print("✅ Page d'accueil accessible")
    except Exception as e:
        print(f"❌ Erreur page d'accueil: {e}")
        return False
    
    # Test de la page de connexion
    try:
        response = client.get(reverse('login'))
        assert response.status_code == 200, f"Page de connexion retourne {response.status_code}"
        print("✅ Page de connexion accessible")
    except Exception as e:
        print(f"❌ Erreur page de connexion: {e}")
        return False
    
    return True


def test_templates():
    """Test des templates"""
    print("\n📄 Test des templates...")
    
    template_files = [
        'interventions/base.html',
        'interventions/home_modern.html',
        'interventions/dashboard_admin.html',
        'interventions/liste_demandes_modern.html',
        'interventions/creer_demande_modern.html',
        'interventions/detail_demande_modern.html',
        'interventions/gestion_utilisateurs.html',
        'interventions/creer_utilisateur.html',
        'interventions/modifier_utilisateur.html',
        'registration/login.html',
    ]
    
    for template in template_files:
        template_path = BASE_DIR / 'templates' / template
        if template_path.exists():
            print(f"✅ Template '{template}' existe")
        else:
            print(f"❌ Template '{template}' manquant")
            return False
    
    return True


def test_static_files():
    """Test des fichiers statiques"""
    print("\n🎨 Test des fichiers statiques...")
    
    static_files = [
        'css/modern-theme.css',
    ]
    
    for static_file in static_files:
        static_path = BASE_DIR / 'static' / static_file
        if static_path.exists():
            print(f"✅ Fichier statique '{static_file}' existe")
        else:
            print(f"❌ Fichier statique '{static_file}' manquant")
            return False
    
    return True


def test_database():
    """Test de la base de données"""
    print("\n💾 Test de la base de données...")
    
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT sqlite_version();")
            version = cursor.fetchone()
            print(f"✅ Base de données SQLite accessible (version: {version[0]})")
    except Exception as e:
        print(f"❌ Erreur base de données: {e}")
        return False
    
    return True


def main():
    """Fonction principale de test"""
    print("🚀 Test d'intégrité du projet GestionJ")
    print("=" * 50)
    
    tests = [
        test_settings,
        test_urls,
        test_models,
        test_views,
        test_templates,
        test_static_files,
        test_database,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"❌ Test {test.__name__} échoué")
        except Exception as e:
            print(f"❌ Test {test.__name__} a levé une exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Résultats: {passed}/{total} tests réussis")
    
    if passed == total:
        print("🎉 Tous les tests sont passés ! Le projet est prêt.")
        return True
    else:
        print("⚠️ Certains tests ont échoué. Vérifiez les erreurs ci-dessus.")
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
