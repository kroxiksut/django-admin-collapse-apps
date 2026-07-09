from django.apps import AppConfig


class TestSupportAppConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tests.test_support_app"
    label = "support"
    verbose_name = "Support"
