import os

# Détermine l'environnement à partir de la variable ENV
env = os.environ.get('ENV', 'dev')

if env == 'prod':
    from .prod import *
elif env == 'dev':
    from .dev import *
else:
    from .dev import *
