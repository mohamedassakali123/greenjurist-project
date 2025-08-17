# GreenJurist - Plateforme de Gestion des Interventions Juridiques

Une plateforme Django moderne pour la gestion des demandes d'interventions juridiques entre communes, secrétaires, maires et juristes.

## 🚀 Fonctionnalités

- **Gestion multi-rôles** : Maires, Secrétaires, Juristes, Administrateurs
- **Système de demandes** : Création, suivi et traitement des demandes juridiques
- **Gestion des pièces jointes** : Upload et téléchargement de documents
- **Dashboard personnalisé** : Interface adaptée à chaque rôle
- **Base de données hybride** : PostgreSQL (données relationnelles) + MongoDB (documents)
- **Interface moderne** : Design responsive avec Bootstrap 5

## 🛠️ Technologies

- **Backend** : Django 4.2.23
- **Base de données** : PostgreSQL + MongoDB
- **Frontend** : Bootstrap 5, HTML5, CSS3, JavaScript
- **Conteneurisation** : Docker & Docker Compose
- **ODM** : MongoEngine pour MongoDB

## 📋 Prérequis

- Python 3.8+
- PostgreSQL
- Docker & Docker Compose (optionnel)
- Git

## 🚀 Installation

### Option 1 : Installation locale

1. **Cloner le repository**
   ```bash
   git clone <votre-repo-url>
   cd greenjurist_project
   ```

2. **Créer un environnement virtuel**
   ```bash
   python -m venv .venv
   
   # Windows
   .\.venv\Scripts\activate
   
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurer l'environnement**
   ```bash
   cp .env.example .env
   # Éditer .env avec vos paramètres
   ```

5. **Configurer la base de données PostgreSQL**
   ```bash
   # Créer la base de données
   createdb projet_interventions
   
   # Appliquer les migrations
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Créer un superutilisateur**
   ```bash
   python manage.py createsuperuser
   ```

7. **Lancer le serveur**
   ```bash
   python manage.py runserver
   ```

### Option 2 : Installation avec Docker

1. **Cloner le repository**
   ```bash
   git clone <votre-repo-url>
   cd greenjurist_project
   ```

2. **Configurer l'environnement**
   ```bash
   cp .env.example .env
   # Éditer .env avec vos paramètres
   ```

3. **Lancer avec Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Appliquer les migrations**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

5. **Créer un superutilisateur**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

6. **Accéder à l'application**
   - Application : http://localhost:8000
   - Mongo Express : http://localhost:8081

## 🔧 Configuration

### Variables d'environnement

Créer un fichier `.env` basé sur `.env.example` :

```env
# Django
SECRET_KEY=votre-clé-secrète
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de données PostgreSQL
DB_NAME=projet_interventions
DB_USER=amirae
DB_PASSWORD=amira123
DB_HOST=localhost
DB_PORT=5432

# MongoDB
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_NAME=greenjurist_mongodb
```

## 👥 Rôles utilisateurs

- **Maire** : Gestion des demandes de sa commune
- **Secrétaire** : Création et suivi des demandes
- **Juriste** : Traitement et réponse aux demandes
- **Administrateur** : Gestion complète du système

## 📁 Structure du projet

```
greenjurist_project/
├── greenjurist_project/     # Configuration Django
├── interventions/           # Application principale
│   ├── models.py           # Modèles PostgreSQL
│   ├── mongo_models.py     # Modèles MongoDB
│   ├── views.py            # Vues Django
│   ├── forms.py            # Formulaires
│   └── templates/          # Templates HTML
├── static/                 # Fichiers statiques
├── media/                  # Fichiers uploadés
├── templates/              # Templates globaux
├── docker-compose.yml      # Configuration Docker
├── requirements.txt        # Dépendances Python
└── README.md              # Ce fichier
```

## 🐳 Services Docker

- **web** : Application Django
- **postgresql** : Base de données PostgreSQL
- **mongodb** : Base de données MongoDB
- **mongo-express** : Interface web MongoDB

## 🔍 Tests

```bash
# Tests unitaires
python manage.py test

# Tests avec couverture
coverage run --source='.' manage.py test
coverage report
```

## 📝 API Endpoints

- `/dashboard/` - Dashboards par rôle
- `/demandes/` - Gestion des demandes
- `/admin/` - Interface d'administration
- `/mongo/` - Interface MongoDB

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📞 Support

Pour toute question ou problème :
- Ouvrir une issue sur GitHub
- Contacter l'équipe de développement

## 🔄 Mises à jour

```bash
# Mettre à jour les dépendances
pip install -r requirements.txt --upgrade

# Mettre à jour Django
python manage.py makemigrations
python manage.py migrate
```

---

**Développé avec ❤️ par l'équipe GreenJurist** 
 