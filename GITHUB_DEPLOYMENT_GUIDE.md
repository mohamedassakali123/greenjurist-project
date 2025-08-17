# 🚀 Guide de Déploiement GitHub - GreenJurist

Ce guide vous accompagne étape par étape pour pousser votre projet GreenJurist sur GitHub de manière sécurisée.

## 📋 Prérequis

- ✅ Git installé sur votre machine
- ✅ Compte GitHub créé
- ✅ Projet Django fonctionnel
- ✅ Tous les fichiers de configuration créés

## 🔧 Préparation du projet

### 1. Vérification des fichiers essentiels

Assurez-vous que ces fichiers sont présents dans votre projet :

```
greenjurist_project/
├── .gitignore              ✅ Fichiers à ignorer
├── requirements.txt         ✅ Dépendances Python
├── README.md               ✅ Documentation
├── env.example             ✅ Variables d'environnement
├── docker-compose.yml      ✅ Configuration Docker
├── Dockerfile              ✅ Image Docker
├── docker-entrypoint.sh    ✅ Script Docker
├── LICENSE                 ✅ Licence MIT
└── .dockerignore           ✅ Fichiers Docker à ignorer
```

### 2. Vérification de la sécurité

⚠️ **IMPORTANT** : Vérifiez que ces fichiers sensibles sont bien dans `.gitignore` :

- `.env` (fichier avec vos vraies variables d'environnement)
- `db.sqlite3` (base de données locale)
- `__pycache__/` (cache Python)
- `.venv/` (environnement virtuel)
- `media/` (fichiers uploadés)
- `staticfiles/` (fichiers statiques collectés)

## 🚀 Commandes Git étape par étape

### Étape 1 : Initialiser le repository Git

```bash
# Naviguer vers le répertoire du projet
cd C:\Users\moham\greenjurist_project

# Initialiser Git
git init
```

### Étape 2 : Vérifier les fichiers qui seront ajoutés

```bash
# Voir les fichiers qui seront trackés
git status

# Voir les fichiers qui seront ignorés
git status --ignored
```

### Étape 3 : Ajouter tous les fichiers (sauf ceux dans .gitignore)

```bash
# Ajouter tous les fichiers
git add .

# Vérifier ce qui a été ajouté
git status
```

### Étape 4 : Faire le premier commit

```bash
# Commit initial
git commit -m "Initial commit: GreenJurist Django application

- Application Django complète avec gestion multi-rôles
- Base de données hybride PostgreSQL + MongoDB
- Interface moderne avec Bootstrap 5
- Configuration Docker complète
- Documentation et guides d'installation"
```

### Étape 5 : Créer le repository sur GitHub

1. **Aller sur GitHub.com** et se connecter
2. **Cliquer sur "New repository"** (bouton vert)
3. **Remplir les informations** :
   - Repository name: `greenjurist-project`
   - Description: `Plateforme Django de gestion des interventions juridiques`
   - Public ou Private (selon votre choix)
   - **NE PAS** cocher "Initialize this repository with a README"
   - **NE PAS** cocher "Add .gitignore"
   - **NE PAS** cocher "Choose a license"

4. **Cliquer sur "Create repository"**

### Étape 6 : Lier votre projet local à GitHub

```bash
# Ajouter l'origine distante (remplacez YOUR_USERNAME par votre nom d'utilisateur GitHub)
git remote add origin https://github.com/YOUR_USERNAME/greenjurist-project.git

# Vérifier que l'origine a été ajoutée
git remote -v
```

### Étape 7 : Pousser le code sur GitHub

```bash
# Pousser vers la branche main
git push -u origin main
```

## 🔍 Vérification post-déploiement

### 1. Vérifier sur GitHub

- ✅ Tous les fichiers sont présents
- ✅ Le README.md s'affiche correctement
- ✅ Les fichiers sensibles ne sont pas visibles
- ✅ La licence MIT est affichée

### 2. Tester le clonage

```bash
# Créer un nouveau dossier de test
mkdir test-clone
cd test-clone

# Cloner le repository
git clone https://github.com/YOUR_USERNAME/greenjurist-project.git

# Vérifier que tout fonctionne
cd greenjurist-project
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 🛡️ Sécurité et bonnes pratiques

### Variables d'environnement

1. **Ne jamais commiter `.env`** :
   ```bash
   # Vérifier que .env n'est pas tracké
   git status
   ```

2. **Utiliser `env.example`** :
   - Copier `env.example` vers `.env`
   - Remplir avec vos vraies valeurs
   - `.env` reste local, `env.example` est sur GitHub

### Base de données

1. **Ne jamais commiter les données** :
   - `db.sqlite3` est dans `.gitignore`
   - Les migrations sont trackées (normal)

2. **Instructions pour les autres développeurs** :
   ```bash
   # Après clonage
   python manage.py migrate
   python manage.py createsuperuser
   ```

## 🔄 Mises à jour futures

### Ajouter de nouveaux fichiers

```bash
git add .
git commit -m "Description des changements"
git push origin main
```

### Mettre à jour des fichiers existants

```bash
git add nom_du_fichier
git commit -m "Mise à jour: description"
git push origin main
```

### Créer une nouvelle branche

```bash
git checkout -b feature/nouvelle-fonctionnalite
# ... faire les modifications ...
git add .
git commit -m "Ajout: nouvelle fonctionnalité"
git push origin feature/nouvelle-fonctionnalite
```

## 🐛 Résolution de problèmes

### Erreur "fatal: remote origin already exists"

```bash
# Supprimer l'origine existante
git remote remove origin

# Ajouter la nouvelle origine
git remote add origin https://github.com/YOUR_USERNAME/greenjurist-project.git
```

### Erreur "fatal: refusing to merge unrelated histories"

```bash
# Si vous avez des commits locaux et distants
git pull origin main --allow-unrelated-histories
```

### Fichiers sensibles accidentellement commités

```bash
# Supprimer du tracking (mais garder localement)
git rm --cached .env
git commit -m "Remove sensitive files"
git push origin main
```

## 📞 Support

Si vous rencontrez des problèmes :

1. **Vérifiez les logs Git** : `git log --oneline`
2. **Vérifiez le statut** : `git status`
3. **Vérifiez les remotes** : `git remote -v`
4. **Consultez la documentation GitHub** : https://docs.github.com/

## ✅ Checklist finale

- [ ] `.gitignore` configuré correctement
- [ ] `requirements.txt` à jour
- [ ] `README.md` complet et informatif
- [ ] `env.example` créé (sans données sensibles)
- [ ] `LICENSE` ajouté
- [ ] Configuration Docker complète
- [ ] Repository GitHub créé
- [ ] Code poussé avec succès
- [ ] Tests de clonage effectués
- [ ] Documentation mise à jour

---

**🎉 Félicitations ! Votre projet GreenJurist est maintenant sur GitHub !**

**Prochaines étapes suggérées :**
- Configurer GitHub Actions pour les tests automatisés
- Ajouter des issues et projets pour organiser le développement
- Configurer les branches de protection
- Ajouter des contributeurs si nécessaire
