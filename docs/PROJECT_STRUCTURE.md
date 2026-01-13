# Structure du Projet

## Vue d'ensemble

```
gestion-de-stock/
│
├── apps/                           # Applications Django
│   ├── __init__.py
│   └── gestion_stock/              # Application principale
│       ├── __init__.py
│       ├── admin.py                # Configuration admin Django
│       ├── apps.py                 # Configuration de l'app
│       ├── models.py               # Modèles de données
│       ├── views.py                # Vues Django
│       ├── urls.py                 # URLs de l'app
│       ├── tests.py                # Tests unitaires
│       └── migrations/             # Migrations de base de données
│
├── templates/                      # Templates HTML (racine)
│   └── gestion_stock/
│       ├── base.html
│       ├── dashboard.html
│       ├── liste_boissons.html
│       ├── form_boisson.html
│       ├── liste_ventes.html
│       ├── form_vente.html
│       ├── liste_approvisionnements.html
│       ├── form_approvisionnement.html
│       ├── liste_categories.html
│       ├── form_categorie.html
│       ├── liste_clients.html
│       ├── form_client.html
│       ├── detail_boisson.html
│       ├── detail_vente.html
│       ├── rapports.html
│       └── analyse_rentabilite.html
│
├── static/                         # Fichiers statiques (racine)
│   └── css/
│       └── style.css
│
├── staticfiles/                    # Fichiers statiques collectés (généré)
├── media/                          # Fichiers uploadés (généré)
│
├── project4/                       # Configuration du projet Django
│   ├── __init__.py
│   ├── asgi.py                     # Configuration ASGI
│   ├── wsgi.py                     # Configuration WSGI
│   ├── urls.py                     # URLs principales
│   └── settings/                   # Settings modulaires
│       ├── __init__.py             # Sélecteur d'environnement
│       ├── base.py                 # Configuration commune
│       ├── dev.py                  # Configuration développement
│       └── prod.py                 # Configuration production
│
├── nginx/                          # Configuration Nginx
│   └── nginx.conf                  # Config reverse proxy
│
├── .git/                           # Repository Git
├── .gitignore                      # Fichiers ignorés par Git
├── .dockerignore                   # Fichiers ignorés par Docker
│
├── .env.dev                        # Variables env développement
├── .env.prod                       # Variables env production
├── .env.example                    # Template de configuration
│
├── Dockerfile                      # Image Docker
├── docker-compose.dev.yml          # Compose développement
├── docker-compose.prod.yml         # Compose production
├── entrypoint.sh                   # Script d'initialisation
│
├── requirements.txt                # Dépendances Python
├── manage.py                       # Gestionnaire Django
├── Makefile                        # Commandes simplifiées
│
├── README.md                       # Documentation principale
├── QUICKSTART.md                   # Guide de démarrage rapide
├── CHANGES.md                      # Changelog des modifications
└── PROJECT_STRUCTURE.md            # Ce fichier
```

## Description des dossiers

### `/apps`
Contient toutes les applications Django du projet. Permet une meilleure organisation et séparation des responsabilités.

### `/templates`
Templates HTML à la racine du projet pour un accès centralisé. Plus facile à maintenir qu'avoir les templates dans chaque app.

### `/static`
Fichiers statiques (CSS, JS, images) à la racine. Collectés dans `/staticfiles` pour la production.

### `/project4/settings`
Configuration Django modulaire :
- `base.py` : Configuration commune à tous les environnements
- `dev.py` : Spécifique au développement (DEBUG=True, SQLite, etc.)
- `prod.py` : Spécifique à la production (DEBUG=False, PostgreSQL, sécurité)
- `__init__.py` : Détecte automatiquement l'environnement via la variable `ENV`

### `/nginx`
Configuration du serveur web Nginx pour la production (reverse proxy, fichiers statiques, etc.)

## Modèles de Données

### Categorie
Catégories de boissons (Sodas, Jus, Eaux, etc.)

### Boisson
Produits en stock avec prix d'achat, prix de vente, quantités, seuils d'alerte

### Client
Informations sur les clients (particuliers, entreprises, revendeurs)

### Vente
Enregistrement des ventes avec moyens de paiement, remises, statuts

### Approvisionnement
Suivi des achats de stock auprès des fournisseurs

### MouvementStock
Historique de tous les mouvements (entrées, sorties, ajustements, pertes)

### InventairePhysique
Inventaires périodiques pour vérification du stock

### LigneInventaire
Détail des inventaires (comparaison stock théorique vs physique)

### Portefeuille
Suivi de la caisse et des opérations financières

## Flux de données

### Vente
1. Création d'une vente → Génération numéro unique
2. Validation → Déduction du stock
3. Enregistrement mouvement de stock
4. Mise à jour du portefeuille

### Approvisionnement
1. Création d'un approvisionnement → Génération numéro unique
2. Réception → Ajout au stock
3. Enregistrement mouvement de stock
4. Mise à jour du portefeuille

### Inventaire
1. Création d'un inventaire
2. Saisie des quantités physiques par produit
3. Calcul des écarts (stock théorique - stock physique)
4. Ajustements si nécessaire

## Variables d'environnement importantes

### Toujours configurées
- `ENV` : dev ou prod (détermine le fichier settings à utiliser)
- `SECRET_KEY` : Clé secrète Django (OBLIGATOIRE en prod)
- `DEBUG` : True/False

### Base de données (prod)
- `DB_NAME` : Nom de la base de données
- `DB_USER` : Utilisateur PostgreSQL
- `DB_PASSWORD` : Mot de passe PostgreSQL
- `DB_HOST` : Hôte (généralement "db" dans Docker)
- `DB_PORT` : Port (généralement 5432)

### Sécurité (prod)
- `ALLOWED_HOSTS` : Domaines autorisés (séparés par des virgules)

## Ports utilisés

### Développement
- `8000` : Django development server
- `5432` : PostgreSQL (si utilisé)

### Production
- `80` : HTTP (Nginx)
- `443` : HTTPS (Nginx, à configurer)
- `8000` : Gunicorn (interne)
- `5432` : PostgreSQL (interne)

## Commandes principales

Voir `Makefile` pour la liste complète des commandes disponibles.

### Développement
```bash
make dev-up              # Démarrer
make dev-down            # Arrêter
make dev-logs            # Voir les logs
make makemigrations      # Créer migrations
make migrate ENV=dev     # Appliquer migrations
```

### Production
```bash
make prod-up             # Démarrer
make prod-down           # Arrêter
make prod-logs           # Voir les logs
make migrate ENV=prod    # Appliquer migrations
```
