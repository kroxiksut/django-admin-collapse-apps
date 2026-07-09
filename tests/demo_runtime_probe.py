from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def main() -> None:
    settings_module = sys.argv[1]
    repo_root = Path(__file__).resolve().parents[1]
    demo_root = repo_root / "demo"

    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    if str(demo_root) not in sys.path:
        sys.path.insert(0, str(demo_root))

    os.environ["DJANGO_SETTINGS_MODULE"] = settings_module

    import django

    django.setup()

    from django.contrib.auth import get_user_model
    from django.core.management import call_command
    from django.test import Client

    call_command("migrate", run_syncdb=True, verbosity=0)
    user_model = get_user_model()
    user_model.objects.update_or_create(
        username="admin",
        defaults={
            "email": "admin@example.com",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        },
    )
    admin_user = user_model.objects.get(username="admin")
    admin_user.set_password("admin")
    admin_user.save(update_fields=["password"])

    client = Client()
    if not client.login(username="admin", password="admin"):
        raise SystemExit("demo admin login failed")

    response = client.get("/admin/auth/user/")
    html = response.content.decode("utf-8")
    start_marker = '<script id="django-admin-collapse-apps-config" type="application/json">'
    start = html.index(start_marker) + len(start_marker)
    end = html.index("</script>", start)
    payload = json.loads(html[start:end])

    result = {
        "status_code": response.status_code,
        "payload": payload,
        "has_auth_sidebar_group": 'class="app-auth module current-app"' in html,
        "has_catalog_sidebar_group": 'class="app-catalog module"' in html,
        "has_orders_sidebar_group": 'class="app-orders module"' in html,
        "has_support_sidebar_group": 'class="app-support module"' in html,
        "has_reports_sidebar_group": 'class="app-reports module"' in html,
    }
    sys.stdout.write(json.dumps(result))


if __name__ == "__main__":
    main()
