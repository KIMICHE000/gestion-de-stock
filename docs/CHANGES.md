# Changements Effectués

Ce document résume les modifications apportées au projet pour le dockeriser et séparer les environnements de développement et production.

## ⚠️ CORRECTIONS CRITIQUES (13/01/2026)

### 1. Version Django Corrigée
- **Problème Initial** : `Django>=6.0.1` n'existe pas (version future non publiée)
- **Correction** : Changé à `Django>=5.1,<6.0`
- **Version Installée** : Django 5.2.10
- **Status** : ✅ Testé et fonctionnel

### 2. Docker Compose Version
- **Problème** : Attribut obsolète `version: '3.8'` causant des warnings
- **Correction** : Supprimé l'attribut `version` des fichiers docker-compose.yml
- **Impact** : Plus de warnings au démarrage

### 3. Fichier .env
- **Ajout** : Création du fichier `.env` à la racine pour le développement
- **Source** : Copie de `.env.dev`
- **Nécessité** : Requis pour l'initialisation de l'environnement

### 4. Base de Données Dev
- **Changement** : Utilisation de PostgreSQL en développement (au lieu de SQLite)
- **Raison** : Cohérence entre dev et prod
- **Impact** : Meilleure stabilité et tests plus fiables

## Structure du Projet

### Réorganisation de l'architecture

1. **Applications** : Déplacées dans le dossier `apps/`
   - `gestion_stock/` → `apps/gestion_stock/`

2. **Templates** : Déplacés à la racine
   - `apps/gestion_stock/templates/` → `templates/`

3. **Static** : Déplacés à la racine
   - `apps/gestion_stock/static/` → `static/`

### Settings Modulaires

Le fichier `project4/settings.py` a été remplacé par une structure modulaire :

```
project4/settings/
├── __init__.py      # Sélecteur d'environnement basé sur ENV
├── base.py          # Configuration commune
├── dev.py           # Configuration développement
└── prod.py          # Configuration production
```

## Dockerisation

### Fichiers Docker créés

1. **Dockerfile** : Image Python 3.11 avec toutes les dépendances
2. **docker-compose.dev.yml** : Configuration pour le développement
3. **docker-compose.prod.yml** : Configuration pour la production avec Nginx
4. **entrypoint.sh** : Script d'initialisation automatique (migrations, collectstatic)
5. **.dockerignore** : Exclusions pour l'image Docker

### Services Docker

#### Développement
- **web** : Django development server (port 8000)
- **db** : PostgreSQL 15 (optionnel, SQLite par défaut)

#### Production
- **web** : Gunicorn (3 workers)
- **db** : PostgreSQL 15
- **nginx** : Serveur web reverse proxy

## Configuration

### Variables d'environnement

1. **.env.dev** : Configuration développement
2. **.env.prod** : Configuration production (à modifier !)
3. **.env.example** : Template de configuration

### Basculement dev/prod

Le système détecte automatiquement l'environnement via la variable `ENV` :
- `ENV=dev` → utilise `settings/dev.py`
- `ENV=prod` → utilise `settings/prod.py`

## Fichiers ajoutés

- `README.md` : Documentation complète du projet
- `CHANGES.md` : Ce fichier
- `Makefile` : Commandes simplifiées
- `.gitignore` : Fichiers à ignorer par Git
- `requirements.txt` : Dépendances Python
- `nginx/nginx.conf` : Configuration Nginx

## Fichiers modifiés

- `apps/gestion_stock/apps.py` : Mise à jour du nom d'app
- `project4/urls.py` : Mise à jour des imports
- `manage.py` : (inchangé, utilise automatiquement les nouveaux settings)

## Sécurité

### En développement
- DEBUG=True
- SECRET_KEY par défaut
- ALLOWED_HOSTS=*

### En production
- DEBUG=False
- SECRET_KEY depuis .env (obligatoire)
- ALLOWED_HOSTS configurables
- HTTPS et sécurité renforcée
- Sessions et cookies sécurisés

## Démarrage rapide

### Développement
```bash
make dev-up
make migrate ENV=dev
make createsuperuser ENV=dev
```

### Production
```bash
# 1. Modifier .env.prod avec vos valeurs
# 2. Lancer
make prod-up
make createsuperuser ENV=prod
```

## Base de données

- **Dev** : SQLite ou PostgreSQL
- **Prod** : PostgreSQL uniquement

## Points d'attention

1. **SECRET_KEY** : Générer une clé forte pour la production
2. **DB_PASSWORD** : Utiliser un mot de passe fort
3. **ALLOWED_HOSTS** : Configurer vos domaines
4. **SSL/HTTPS** : Configurer un certificat (Let's Encrypt recommandé)
5. **Fichiers .env** : Ne jamais les committer sur Git

## Prochaines étapes recommandées

1. Configurer un certificat SSL pour la production
2. Configurer les emails (SMTP)
3. Configurer un service de monitoring
4. Mettre en place des backups automatiques
5. Configurer un CDN pour les fichiers statiques
