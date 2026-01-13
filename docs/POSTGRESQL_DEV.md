# PostgreSQL en Développement

## ✅ Changement Effectué

Le projet utilise maintenant **PostgreSQL** pour l'environnement de développement (au lieu de SQLite).

## 🎯 Raisons du Changement

1. **Cohérence Dev/Prod** : Garantit que le comportement de la base de données est identique en développement et en production
2. **Tests fiables** : Les tests reflètent exactement le comportement en production
3. **Fonctionnalités PostgreSQL** : Accès à toutes les fonctionnalités spécifiques à PostgreSQL
4. **Moins de surprises** : Évite les différences de comportement entre SQLite et PostgreSQL

## 📝 Configuration

### Fichier modifié : `project4/settings/dev.py`

**Avant** (SQLite) :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

**Après** (PostgreSQL) :
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'gestion_stock_dev'),
        'USER': os.environ.get('DB_USER', 'postgres'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'postgres'),
        'HOST': os.environ.get('DB_HOST', 'db'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

### Variables d'environnement (`.env.dev`)

```env
DB_NAME=gestion_stock_dev
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432
```

## ✅ Tests de Validation

### 1. Connexion à PostgreSQL
```bash
$ docker-compose -f docker-compose.dev.yml exec db psql -U postgres -d gestion_stock_dev -c "\dt"
✅ 18 tables créées
```

### 2. Migrations Django
```bash
✅ 21 migrations appliquées automatiquement
- contenttypes : 2
- auth : 12
- admin : 3
- gestion_stock : 3
- sessions : 1
```

### 3. Application Web
```bash
$ curl http://localhost:8000/
✅ HTTP 200 - Application accessible
```

### 4. Tables Créées

Liste des tables PostgreSQL :

```
auth_group
auth_group_permissions
auth_permission
auth_user
auth_user_groups
auth_user_user_permissions
django_admin_log
django_content_type
django_migrations
django_session
gestion_stock_approvisionnement
gestion_stock_boisson
gestion_stock_categorie
gestion_stock_client
gestion_stock_inventairephysique
gestion_stock_ligneinventaire
gestion_stock_mouvementstock
gestion_stock_portefeuille
gestion_stock_vente
```

## 🔧 Commandes Utiles

### Accéder à PostgreSQL
```bash
# Via psql
docker-compose -f docker-compose.dev.yml exec db psql -U postgres -d gestion_stock_dev

# Lister les tables
docker-compose -f docker-compose.dev.yml exec db psql -U postgres -d gestion_stock_dev -c "\dt"

# Voir les données d'une table
docker-compose -f docker-compose.dev.yml exec db psql -U postgres -d gestion_stock_dev -c "SELECT * FROM gestion_stock_boisson;"
```

### Sauvegarder la base de données
```bash
docker-compose -f docker-compose.dev.yml exec db pg_dump -U postgres gestion_stock_dev > backup_dev.sql
```

### Restaurer une sauvegarde
```bash
docker-compose -f docker-compose.dev.yml exec -T db psql -U postgres gestion_stock_dev < backup_dev.sql
```

### Réinitialiser la base de données
```bash
# Arrêter les conteneurs
docker-compose -f docker-compose.dev.yml down

# Supprimer le volume PostgreSQL
docker volume rm gestion-de-stock_postgres_data_dev

# Redémarrer (créera une nouvelle base vide)
docker-compose -f docker-compose.dev.yml up -d
```

## 📊 Comparaison SQLite vs PostgreSQL

| Aspect | SQLite | PostgreSQL |
|--------|--------|------------|
| Type | Fichier local | Serveur de base de données |
| Performances | Bonnes pour petits volumes | Excellentes pour tous volumes |
| Concurrence | Limitée | Excellente |
| Fonctionnalités | Basiques | Avancées (JSON, arrays, etc.) |
| Production | Non recommandé | Recommandé |
| Cohérence Dev/Prod | ❌ Différent | ✅ Identique |

## 🎯 Impact sur le Développement

### Avantages
- ✅ Cohérence totale entre dev et prod
- ✅ Pas de surprises lors du déploiement
- ✅ Tests plus fiables
- ✅ Accès aux fonctionnalités PostgreSQL
- ✅ Isolation dans Docker

### Points d'attention
- 🔍 Conteneur supplémentaire (db) à gérer
- 🔍 Temps de démarrage légèrement plus long (~5 secondes)
- 🔍 Consommation mémoire légèrement supérieure

## 📈 Statut Actuel

```
Service                  Status    Database
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
gestion-de-stock-web-1   ✅ UP     PostgreSQL
gestion-de-stock-db-1    ✅ UP     gestion_stock_dev
```

## 📚 Documentation Mise à Jour

Les fichiers suivants ont été mis à jour :

- ✅ `project4/settings/dev.py` - Configuration PostgreSQL
- ✅ `README.md` - Documentation mise à jour
- ✅ `docs/QUICKSTART.md` - Section SQLite supprimée
- ✅ `docs/CHANGES.md` - Changement documenté

## 🚀 Pour Commencer

Le projet est prêt à l'emploi avec PostgreSQL :

```bash
# Le projet tourne déjà avec PostgreSQL
# Vérifier le status
docker-compose -f docker-compose.dev.yml ps

# Accéder à l'application
open http://localhost:8000
```

---

**Date** : 13 janvier 2026
**Status** : ✅ Opérationnel
**Base de données** : PostgreSQL 15-alpine
**Environment** : Développement (dev)
