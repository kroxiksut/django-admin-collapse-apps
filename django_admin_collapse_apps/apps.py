from django.apps import AppConfig


class DjangoAdminCollapseAppsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "django_admin_collapse_apps"
    verbose_name = "Django Admin Collapse Apps"

    def ready(self) -> None:
        from . import checks  # noqa: F401
