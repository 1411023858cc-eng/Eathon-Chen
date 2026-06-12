from django.apps import AppConfig


class ProductionDataConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.production_data'
