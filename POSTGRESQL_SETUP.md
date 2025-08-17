# 🐘 Configuration PostgreSQL pour GestionJ

## 📋 Vue d'ensemble

Ce document explique comment configurer PostgreSQL pour le projet GestionJ, une application Django de gestion des interventions juridiques entre les juristes de l'État et les communes du Groenland.

## 🎯 Objectifs

- ✅ Remplacer SQLite par PostgreSQL
- ✅ Configurer une base de données robuste pour la production
- ✅ Améliorer les performances des requêtes
- ✅ Assurer l'intégrité des données

## 🔧 Prérequis

### 1. Installation de PostgreSQL

**Windows :**
```bash
# Télécharger depuis https://www.postgresql.org/download/windows/
# Ou utiliser Chocolatey :
choco install postgresql
```

**Linux (Ubuntu/Debian) :**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

**macOS :**
```bash
# Avec Homebrew
brew install postgresql
```

### 2. Installation des dépendances Python

```bash
pip install psycopg2-binary
```

## 🗄️ Configuration PostgreSQL

### 1. Créer l'utilisateur et la base de données

Connectez-vous à PostgreSQL en tant que superutilisateur :

```bash
# Windows
psql -U postgres

# Linux/macOS
sudo -u postgres psql
```

Exécutez les commandes SQL suivantes :

```sql
-- Créer l'utilisateur
CREATE USER amirae WITH PASSWORD 'amira123';

-- Créer la base de données
CREATE DATABASE projet_interventions OWNER amirae;

-- Accorder les privilèges
GRANT ALL PRIVILEGES ON DATABASE projet_interventions TO amirae;

-- Se connecter à la base de données
\c projet_interventions

-- Accorder les privilèges sur le schéma public
GRANT ALL ON SCHEMA public TO amirae;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO amirae;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO amirae;
```

### 2. Vérifier la connexion

```bash
psql -h localhost -U amirae -d projet_interventions
# Mot de passe : amira123
```

## ⚙️ Configuration Django

### 1. Paramètres dans `settings.py`

La configuration PostgreSQL est déjà configurée dans `greenjurist_project/settings.py` :

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'projet_interventions',
        'USER': 'amirae',
        'PASSWORD': 'amira123',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 2. Variables d'environnement (recommandé)

Pour la production, utilisez des variables d'environnement :

```python
import os
from decouple import config

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='projet_interventions'),
        'USER': config('DB_USER', default='amirae'),
        'PASSWORD': config('DB_PASSWORD', default='amira123'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}
```

Créer un fichier `.env` :
```env
DB_NAME=projet_interventions
DB_USER=amirae
DB_PASSWORD=amira123
DB_HOST=localhost
DB_PORT=5432
```

## 🚀 Migration des données

### 1. Créer les migrations

```bash
python manage.py makemigrations
```

### 2. Appliquer les migrations

```bash
python manage.py migrate
```

### 3. Créer un superutilisateur

```bash
python manage.py createsuperuser
```

### 4. Initialiser les données de test

```bash
python setup_postgresql_data.py
```

## 🧪 Tests de validation

### 1. Test de connexion

```bash
python test_postgresql.py
```

### 2. Test de la base de données Django

```bash
python test_database.py
```

### 3. Test de l'application

```bash
python manage.py runserver
```

Puis accédez à `http://127.0.0.1:8000`

## 📊 Avantages de PostgreSQL

### Performance
- **Indexation avancée** : B-tree, Hash, GiST, SP-GiST, GIN, BRIN
- **Optimiseur de requêtes** sophistiqué
- **Support des requêtes complexes** avec CTE, fenêtrage

### Intégrité
- **Contraintes de clés étrangères** robustes
- **Contraintes de vérification** personnalisées
- **Transactions ACID** complètes

### Fonctionnalités avancées
- **Types de données** personnalisés
- **Triggers** et **fonctions** stockées
- **Support JSON/JSONB** natif
- **Recherche plein texte** intégrée

## 🔒 Sécurité

### Bonnes pratiques

1. **Changer les mots de passe par défaut**
2. **Utiliser des variables d'environnement**
3. **Limiter les privilèges utilisateur**
4. **Configurer le pare-feu**
5. **Sauvegardes régulières**

### Configuration de sécurité

```sql
-- Créer un utilisateur avec privilèges limités
CREATE USER gestionj_app WITH PASSWORD 'mot_de_passe_securise';

-- Accorder seulement les privilèges nécessaires
GRANT CONNECT ON DATABASE projet_interventions TO gestionj_app;
GRANT USAGE ON SCHEMA public TO gestionj_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO gestionj_app;
```

## 📈 Monitoring et maintenance

### Commandes utiles

```sql
-- Vérifier l'espace disque
SELECT pg_size_pretty(pg_database_size('projet_interventions'));

-- Lister les connexions actives
SELECT * FROM pg_stat_activity;

-- Vérifier les performances
SELECT * FROM pg_stat_user_tables;
```

### Sauvegarde

```bash
# Sauvegarde complète
pg_dump -h localhost -U amirae projet_interventions > backup.sql

# Restauration
psql -h localhost -U amirae projet_interventions < backup.sql
```

## 🐛 Dépannage

### Erreurs courantes

1. **Erreur de connexion**
   ```
   FATAL: password authentication failed
   ```
   **Solution :** Vérifier le mot de passe et les permissions

2. **Base de données n'existe pas**
   ```
   FATAL: database "projet_interventions" does not exist
   ```
   **Solution :** Créer la base de données

3. **Permission refusée**
   ```
   ERROR: permission denied for table
   ```
   **Solution :** Accorder les privilèges nécessaires

### Scripts de diagnostic

```bash
# Test de connexion
python test_postgresql.py

# Vérification Django
python manage.py check

# Test de la base de données
python test_database.py
```

## 📚 Ressources

- [Documentation PostgreSQL](https://www.postgresql.org/docs/)
- [Django Database Documentation](https://docs.djangoproject.com/en/5.2/ref/databases/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)

## ✅ Checklist de validation

- [ ] PostgreSQL installé et en cours d'exécution
- [ ] Utilisateur `amirae` créé avec mot de passe `amira123`
- [ ] Base de données `projet_interventions` créée
- [ ] Privilèges accordés à l'utilisateur
- [ ] `psycopg2-binary` installé
- [ ] Configuration Django mise à jour
- [ ] Migrations appliquées
- [ ] Superutilisateur créé
- [ ] Données de test initialisées
- [ ] Tests de validation passés
- [ ] Application accessible via `http://127.0.0.1:8000`

---

**🎉 Félicitations ! Votre projet GestionJ est maintenant configuré avec PostgreSQL !**


