# Système de Gestion de Stock de Boissons

Application Django 5.2 pour la gestion complète d'un stock de boissons avec suivi des ventes, approvisionnements et analyse de rentabilité.

## Fonctionnalités

- Gestion des catégories et boissons
- Suivi des stocks avec alertes de rupture
- Gestion des clients
- Enregistrement des ventes avec différents moyens de paiement
- Suivi des approvisionnements
- Analyse de rentabilité
- Historique des mouvements de stock
- Inventaires physiques
- Gestion du portefeuille/caisse

## Structure du Projet

```
gestion-de-stock/
├── apps/                      # Applications Django
│   └── gestion_stock/        # Application principale
├── templates/                 # Templates HTML (à la racine)
│   └── gestion_stock/
├── static/                    # Fichiers statiques (CSS, JS, images)
│   └── css/
├── media/                     # Fichiers uploadés (créé automatiquement)
├── project4/                  # Configuration du projet
│   ├── settings/             # Settings modulaires
│   │   ├── __init__.py       # Sélecteur d'environnement
│   │   ├── base.py           # Settings communs
│   │   ├── dev.py            # Settings de développement
│   │   └── prod.py           # Settings de production
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── nginx/                     # Configuration Nginx
│   └── nginx.conf
├── docker-compose.dev.yml     # Docker Compose pour dev
├── docker-compose.prod.yml    # Docker Compose pour prod
├── Dockerfile
├── requirements.txt
├── .env.dev                   # Variables d'environnement dev
├── .env.prod                  # Variables d'environnement prod
├── .env.example               # Exemple de configuration
├── .gitignore
└── manage.py
```

## Prérequis

- Docker et Docker Compose
- Git

## Installation et Démarrage

### Environnement de Développement (dev)

1. Cloner le repository
```bash
git clone <url-du-repo>
cd gestion-de-stock
```

2. Copier et configurer les variables d'environnement
```bash
cp .env.dev .env
```

3. Modifier `.env.dev` selon vos besoins (optionnel)

python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

4. Lancer les conteneurs Docker
```bash
docker-compose -f docker-compose.dev.yml up -d --build
```

5. Créer un superutilisateur
```bash
docker-compose -f docker-compose.dev.yml exec web python manage.py createsuperuser
```

6. Accéder à l'application
- Application : http://localhost:8000
- Admin : http://localhost:8000/admin

### Environnement de Production (prod)

1. Copier et configurer les variables d'environnement
```bash
cp .env.example .env.prod
```

2. **IMPORTANT** : Modifier `.env.prod` avec des valeurs sécurisées
```env
SECRET_KEY=votre-clé-secrète-très-longue-et-aléatoire
DB_PASSWORD=mot-de-passe-fort
ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com
```

3. Lancer les conteneurs Docker
```bash
docker-compose -f docker-compose.prod.yml up -d --build
```

4. Exécuter les migrations
```bash
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate
```

5. Créer un superutilisateur
```bash
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser
```

6. Accéder à l'application via votre domaine

## Commandes Utiles

Un fichier `Makefile` est fourni pour simplifier les commandes courantes :

```bash
# Voir toutes les commandes disponibles
make help

# Développement
make dev-up              # Démarrer les services
make dev-down            # Arrêter les services
make dev-logs            # Voir les logs
make makemigrations      # Créer les migrations
make migrate ENV=dev     # Appliquer les migrations
make createsuperuser ENV=dev  # Créer un superutilisateur
make shell ENV=dev       # Ouvrir le shell Django
make collectstatic ENV=dev    # Collecter les fichiers statiques

# Production
make prod-up             # Démarrer les services
make prod-down           # Arrêter les services
make prod-logs           # Voir les logs
make migrate ENV=prod    # Appliquer les migrations
make createsuperuser ENV=prod  # Créer un superutilisateur
make shell ENV=prod      # Ouvrir le shell Django
make collectstatic ENV=prod    # Collecter les fichiers statiques
```

### Commandes Docker Compose directes

#### Développement

```bash
# Démarrer les services
docker-compose -f docker-compose.dev.yml up -d

# Arrêter les services
docker-compose -f docker-compose.dev.yml down

# Voir les logs
docker-compose -f docker-compose.dev.yml logs -f

# Exécuter des commandes Django
docker-compose -f docker-compose.dev.yml exec web python manage.py [commande]

# Créer les migrations
docker-compose -f docker-compose.dev.yml exec web python manage.py makemigrations

# Appliquer les migrations
docker-compose -f docker-compose.dev.yml exec web python manage.py migrate

# Collecter les fichiers statiques
docker-compose -f docker-compose.dev.yml exec web python manage.py collectstatic --noinput
```

#### Production

```bash
# Démarrer les services
docker-compose -f docker-compose.prod.yml up -d

# Arrêter les services
docker-compose -f docker-compose.prod.yml down

# Voir les logs
docker-compose -f docker-compose.prod.yml logs -f

# Exécuter des commandes Django
docker-compose -f docker-compose.prod.yml exec web python manage.py [commande]

# Backup de la base de données
docker-compose -f docker-compose.prod.yml exec db pg_dump -U postgres gestion_stock_prod > backup.sql

# Restore de la base de données
docker-compose -f docker-compose.prod.yml exec -T db psql -U postgres gestion_stock_prod < backup.sql
```

## Basculer entre dev et prod

Le système utilise la variable d'environnement `ENV` pour déterminer l'environnement :

- `ENV=dev` : Utilise `project4/settings/dev.py`
- `ENV=prod` : Utilise `project4/settings/prod.py`

Cette variable est automatiquement définie dans les fichiers docker-compose respectifs.

## Configuration

### Bases de données

- **Dev** : PostgreSQL
- **Prod** : PostgreSQL

### Serveur web

- **Dev** : Django development server
- **Prod** : Gunicorn + Nginx

### Base de données

Les deux environnements utilisent PostgreSQL pour garantir la cohérence entre dev et prod.

## Sécurité en Production

Avant de déployer en production, assurez-vous de :

1. Générer une nouvelle `SECRET_KEY` forte
2. Définir `DEBUG=False`
3. Configurer correctement `ALLOWED_HOSTS`
4. Utiliser un mot de passe fort pour PostgreSQL
5. Configurer SSL/HTTPS (certificat Let's Encrypt recommandé)
6. Ne jamais committer les fichiers `.env.*` dans Git

## Modèles de Données

- **Categorie** : Catégories de boissons
- **Boisson** : Produits en stock
- **Client** : Informations clients
- **Vente** : Enregistrement des ventes
- **Approvisionnement** : Suivi des achats de stock
- **MouvementStock** : Historique des mouvements
- **InventairePhysique** : Inventaires périodiques
- **LigneInventaire** : Détail des inventaires
- **Portefeuille** : Suivi de la caisse

## Technologie

- Django 5.2
- Python 3.11
- PostgreSQL 15
- Nginx
- Gunicorn
- Docker & Docker Compose

## Support

Pour toute question ou problème, créez une issue sur le repository.

## Licence

[À définir]
