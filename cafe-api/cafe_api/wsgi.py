"""
WSGI config for cafe_api project.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cafe_api.settings')

application = get_wsgi_application()