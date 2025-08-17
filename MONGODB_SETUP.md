# 🍃 Intégration MongoDB - GreenJurist Project

## 📋 Vue d'ensemble

Ce projet Django utilise maintenant **deux bases de données** :

- **PostgreSQL** : Base de données relationnelle principale pour les données structurées
- **MongoDB** : Base de données NoSQL pour les documents PDF et logs d'activité

## 🏗️ Architecture

### PostgreSQL (Base principale)
- **Utilisation** : Données relationnelles, authentification, sessions Django
- **Modèles** : User, Demande, Commune, Theme, PieceJointe
- **Avantages** : Intégrité référentielle, transactions ACID, requêtes SQL complexes

### MongoDB (Base secondaire)
- **Utilisation** : Documents PDF, métadonnées de fichiers, logs d'activité
- **Modèles** : DocumentPDF, FileMetadata, ActivityLog
- **Avantages** : Flexibilité des schémas, stockage de documents, performances pour les lectures

## 🚀 Installation et Configuration

### 1. Dépendances

```bash
# Installation des packages MongoDB
pip install mongoengine>=0.27.0 pymongo>=4.6.0
```

### 2. Configuration Docker

```bash
# Démarrer les services avec Docker Compose
docker-compose up -d

# Services disponibles :
# - PostgreSQL : localhost:5432
# - MongoDB : localhost:27017
# - Mongo Express : http://localhost:8081
```

### 3. Configuration Django

Le fichier `settings.py` contient :

```python
# Configuration PostgreSQL (principale)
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

# Configuration MongoDB (secondaire)
MONGODB_CONFIG = {
    'host': 'localhost',
    'port': 27017,
    'db': 'greenjurist_docs',
    'username': 'admin',
    'password': 'admin123',
    'authentication_source': 'admin',
}
```

## 📁 Structure des fichiers

```
greenjurist_project/
├── interventions/
│   ├── models.py          # Modèles PostgreSQL (Django ORM)
│   ├── mongo_models.py    # Modèles MongoDB (mongoengine)
│   ├── views.py           # Vues principales
│   ├── mongo_views.py     # Vues MongoDB
│   └── apps.py            # Initialisation MongoDB
├── templates/interventions/
│   ├── mongo_dashboard.html
│   ├── mongo_demande_upload.html
│   └── mongo_demandes_liste.html
├── mongo-init/
│   └── init.js            # Script d'initialisation MongoDB
├── docker-compose.yml     # Configuration Docker
└── requirements.txt       # Dépendances Python
```

## 🗄️ Modèles MongoDB

### DocumentPDF
```python
class DocumentPDF(Document):
    title = StringField(required=True, max_length=200)
    filename = StringField(required=True, max_length=255)
    file_path = StringField(required=True)
    file_size = IntField(required=True)
    description = StringField(max_length=1000)
    tags = ListField(StringField(), default=list)
    created_at = DateTimeField(default=datetime.utcnow)
    created_by = StringField(required=True)
    is_public = BooleanField(default=True)
```

### FileMetadata
```python
class FileMetadata(Document):
    original_filename = StringField(required=True, max_length=255)
    stored_filename = StringField(required=True, max_length=255)
    file_path = StringField(required=True)
    file_size = IntField(required=True)
    mime_type = StringField(required=True)
    uploaded_by = StringField(required=True)
    related_demande_id = IntField()  # Lien vers PostgreSQL
```

### ActivityLog
```python
class ActivityLog(Document):
    action = StringField(required=True, max_length=100)
    timestamp = DateTimeField(default=datetime.utcnow)
    user_id = StringField(required=True)
    details = StringField()  # JSON string
    ip_address = StringField()
    level = StringField(choices=['INFO', 'WARNING', 'ERROR', 'CRITICAL'])
```

## 🔗 Intégration PostgreSQL ↔ MongoDB

### Liaison entre les bases
- Les modèles MongoDB stockent les IDs PostgreSQL pour les relations
- Exemple : `related_demande_id` dans `FileMetadata` pointe vers `Demande.id`

### Fonctions utilitaires
```python
# Log d'activité automatique
log_activity(
    action="pdf_uploaded",
    user_id=str(request.user.id),
    details={"title": "Document", "demande_id": 123},
    ip_address=request.META.get('REMOTE_ADDR')
)

# Récupération des logs d'un utilisateur
logs = get_user_activity_logs(user_id, limit=50)

# Récupération des logs récents
recent_logs = get_recent_activity_logs(limit=100)
```

## 🌐 URLs et Vues

### Dashboard MongoDB
- **URL** : `/mongodb/dashboard/`
- **Vue** : `mongo_dashboard`
- **Fonction** : Affiche les statistiques et documents PDF

### Upload de documents
- **URL** : `/mongodb/upload/`
- **Vue** : `mongo_demande_upload`
- **Fonction** : Upload de fichiers PDF avec métadonnées

### API MongoDB
- **Documents** : `/api/mongodb/documents/`
- **Logs** : `/api/mongodb/logs/`
- **Format** : JSON

## 🧪 Tests

### Script de test complet
```bash
python test_mongodb_connection.py
```

Ce script teste :
- Connexion à MongoDB
- Création/récupération de documents
- Logs d'activité
- Intégration avec PostgreSQL

## 🔧 Maintenance

### Sauvegarde MongoDB
```bash
# Sauvegarde de la base MongoDB
docker exec greenjurist_mongodb mongodump --db greenjurist_docs --out /backup

# Restauration
docker exec greenjurist_mongodb mongorestore --db greenjurist_docs /backup/greenjurist_docs
```

### Monitoring
- **Mongo Express** : http://localhost:8081
- **Logs Docker** : `docker-compose logs mongodb`
- **Statistiques** : Dashboard MongoDB intégré

## 🚨 Points d'attention

### Sécurité
- MongoDB utilise l'authentification par défaut
- Les fichiers PDF sont stockés sur le système de fichiers
- Les métadonnées sensibles sont dans MongoDB

### Performance
- Index créés automatiquement sur les champs fréquemment utilisés
- Pagination implémentée pour les grandes collections
- Connexion lazy pour éviter les erreurs au démarrage

### Cohérence
- Pas de transactions distribuées entre PostgreSQL et MongoDB
- Utiliser les logs d'activité pour tracer les opérations
- Vérifier l'intégrité des fichiers avec les métadonnées

## 📈 Évolutions futures

### Fonctionnalités prévues
- [ ] Recherche full-text dans les PDF
- [ ] Versioning des documents
- [ ] Compression automatique des fichiers
- [ ] Synchronisation bidirectionnelle
- [ ] API GraphQL unifiée

### Optimisations
- [ ] Cache Redis pour les métadonnées
- [ ] Index géospatiaux pour les communes
- [ ] Agrégations MongoDB pour les statistiques
- [ ] Streaming des fichiers volumineux

## 🆘 Dépannage

### Erreurs courantes

1. **Connexion MongoDB échouée**
   ```bash
   # Vérifier que MongoDB est démarré
   docker-compose ps
   docker-compose logs mongodb
   ```

2. **Import mongoengine échoué**
   ```bash
   # Réinstaller les dépendances
   pip install -r requirements.txt
   ```

3. **Permissions de fichiers**
   ```bash
   # Créer le dossier media
   mkdir -p media/documents
   chmod 755 media/documents
   ```

### Logs utiles
```bash
# Logs Django
python manage.py runserver

# Logs MongoDB
docker-compose logs -f mongodb

# Logs PostgreSQL
docker-compose logs -f postgresql
```

## 📞 Support

Pour toute question sur l'intégration MongoDB :
1. Consulter les logs d'activité dans MongoDB
2. Vérifier la configuration dans `settings.py`
3. Tester avec le script `test_mongodb_connection.py`
4. Consulter la documentation mongoengine

---

**Note** : Cette intégration permet d'utiliser le meilleur des deux mondes : la robustesse de PostgreSQL pour les données relationnelles et la flexibilité de MongoDB pour les documents et logs.

