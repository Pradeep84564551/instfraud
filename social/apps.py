from django.apps import AppConfig


class SocialConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'social'
    def ready(self):
        # Ensure template tags package is recognized
        import social.templatetags  # noqa: F401
