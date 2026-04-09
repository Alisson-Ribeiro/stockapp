from .base import *

DEBUG = True

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# Mostrar emails no console durante desenvolvimento
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
