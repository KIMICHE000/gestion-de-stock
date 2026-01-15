.PHONY: help dev-up dev-down dev-logs prod-up prod-down prod-logs migrate createsuperuser shell

help:
	@echo "Commandes disponibles:"
	@echo "  make dev-up          - Démarrer l'environnement de développement"
	@echo "  make dev-down        - Arrêter l'environnement de développement"
	@echo "  make dev-logs        - Voir les logs de développement"
	@echo "  make prod-up         - Démarrer l'environnement de production"
	@echo "  make prod-down       - Arrêter l'environnement de production"
	@echo "  make prod-logs       - Voir les logs de production"
	@echo "  make migrate ENV=dev - Exécuter les migrations (ENV=dev ou ENV=prod)"
	@echo "  make makemigrations  - Créer les migrations (dev uniquement)"
	@echo "  make createsuperuser - Créer un superutilisateur (spécifier ENV)"
	@echo "  make shell ENV=dev   - Ouvrir le shell Django (spécifier ENV)"
	@echo "  make collectstatic   - Collecter les fichiers statiques (spécifier ENV)"

# Développement
dev-up:
	docker-compose -f docker-compose.dev.yml up -d --build

dev-down:
	docker-compose -f docker-compose.dev.yml down

dev-logs:
	docker-compose -f docker-compose.dev.yml logs -f

# Production
prod-up:
	docker-compose -f docker-compose.prod.yml up -d --build

prod-down:
	docker-compose -f docker-compose.prod.yml down

prod-logs:
	docker-compose -f docker-compose.prod.yml logs -f

# Commandes Django
migrate:
ifeq ($(ENV),prod)
	docker-compose -f docker-compose.prod.yml exec web python manage.py migrate
else
	docker-compose -f docker-compose.dev.yml exec web python manage.py migrate
endif

makemigrations:
	docker-compose -f docker-compose.dev.yml exec web python manage.py makemigrations

createsuperuser:
ifeq ($(ENV),prod)
	docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser
else
	docker-compose -f docker-compose.dev.yml exec web python manage.py createsuperuser
endif

shell:
ifeq ($(ENV),prod)
	docker-compose -f docker-compose.prod.yml exec web python manage.py shell
else
	docker-compose -f docker-compose.dev.yml exec web python manage.py shell
endif

collectstatic:
ifeq ($(ENV),prod)
	docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
else
	docker-compose -f docker-compose.dev.yml exec web python manage.py collectstatic --noinput
endif
