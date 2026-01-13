# Guide de Démarrage Rapide

## Prérequis

- Docker et Docker Compose installés
- Git installé

## Démarrage en 5 minutes (Développement)

### 1. Cloner le projet (si pas encore fait)

```bash
git clone <url-du-repo>
cd gestion-de-stock
```

### 2. Lancer le projet

```bash
make dev-up
```

Cette commande va :
- Construire l'image Docker
- Démarrer PostgreSQL
- Démarrer Django
- Exécuter les migrations automatiquement
- Collecter les fichiers statiques

### 3. Créer un superutilisateur

```bash
make createsuperuser ENV=dev
```

Suivez les instructions pour créer votre compte admin.

### 4. Accéder à l'application

- Application : http://localhost:8000
- Interface Admin : http://localhost:8000/admin

### 5. Voir les logs (optionnel)

```bash
make dev-logs
```

## Arrêter le projet

```bash
make dev-down
```

## Base de Données

Le projet utilise PostgreSQL en développement et en production pour garantir la cohérence.

Configuration par défaut dans `.env.dev` :
```env
DB_NAME=gestion_stock_dev
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432
```

Les migrations sont appliquées automatiquement au démarrage des conteneurs Docker.

## Commandes utiles

```bash
# Voir toutes les commandes
make help

# Créer des migrations
make makemigrations

# Appliquer les migrations
make migrate ENV=dev

# Ouvrir le shell Django
make shell ENV=dev

# Voir les logs
make dev-logs

# Redémarrer les services
make dev-down
make dev-up
```

## Problèmes courants

### Le port 8000 est déjà utilisé

Modifier le port dans `docker-compose.dev.yml` :

```yaml
ports:
  - "8001:8000"  # Utilisez 8001 au lieu de 8000
```

### Erreur de connexion à la base de données

Attendez quelques secondes que PostgreSQL démarre complètement, puis :

```bash
make dev-down
make dev-up
```

### Les migrations ne s'appliquent pas

Exécutez manuellement :

```bash
make migrate ENV=dev
```

## Développement sans Docker

Si vous préférez développer sans Docker :

1. Créer un environnement virtuel :
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

2. Installer les dépendances :
```bash
pip install -r requirements.txt
```

3. Configurer les variables d'environnement :
```bash
export ENV=dev  # Linux/Mac
# ou
set ENV=dev  # Windows
```

4. Exécuter les migrations :
```bash
python manage.py migrate
```

5. Créer un superutilisateur :
```bash
python manage.py createsuperuser
```

6. Lancer le serveur :
```bash
python manage.py runserver
```

## Production

Pour déployer en production, consultez le fichier README.md section "Environnement de Production".

**IMPORTANT** : Modifiez `.env.prod` avant de déployer en production !
