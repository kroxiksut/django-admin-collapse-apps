from __future__ import annotations

import importlib.util
import os
import sys
from decimal import Decimal
from pathlib import Path


def configure_environment() -> None:
    demo_root = Path(__file__).resolve().parent
    if str(demo_root) not in sys.path:
        sys.path.insert(0, str(demo_root))

    # Prefer an installed django_admin_collapse_apps package; fall back to the
    # in-repo source tree only when it is not installed. See demo/manage.py.
    if importlib.util.find_spec("django_admin_collapse_apps") is None:
        repo_root = demo_root.parent
        if str(repo_root) not in sys.path:
            sys.path.insert(0, str(repo_root))

    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE",
        "demo_project.settings.all_apps",
    )


def bootstrap() -> None:
    configure_environment()

    import django

    django.setup()

    from django.contrib.auth import get_user_model

    from demo_apps.catalog.models import Brand, Category, Product
    from demo_apps.orders.models import Customer, Order, OrderItem
    from demo_apps.reports.models import Report, ReportSnapshot
    from demo_apps.support.models import Ticket, TicketNote

    user_model = get_user_model()
    admin_user, created = user_model.objects.get_or_create(
        username="admin",
        defaults={
            "email": "admin@example.com",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
        },
    )
    admin_user.is_staff = True
    admin_user.is_superuser = True
    admin_user.is_active = True
    admin_user.email = "admin@example.com"
    admin_user.set_password("admin")
    admin_user.save()

    category, _ = Category.objects.get_or_create(
        name="Hardware",
        defaults={"slug": "hardware"},
    )
    accessories, _ = Category.objects.get_or_create(
        name="Accessories",
        defaults={"slug": "accessories"},
    )
    brand, _ = Brand.objects.get_or_create(
        name="Northwind Devices",
        defaults={"website": "https://example.invalid/northwind-devices"},
    )
    Product.objects.get_or_create(
        sku="NW-KEY-01",
        defaults={
            "name": "Mechanical Keyboard",
            "category": category,
            "brand": brand,
            "price": Decimal("129.00"),
            "is_active": True,
        },
    )
    Product.objects.get_or_create(
        sku="NW-MSE-01",
        defaults={
            "name": "Wireless Mouse",
            "category": accessories,
            "brand": brand,
            "price": Decimal("79.00"),
            "is_active": True,
        },
    )
    Product.objects.get_or_create(
        sku="NW-HUB-01",
        defaults={
            "name": "USB-C Dock",
            "category": accessories,
            "brand": brand,
            "price": Decimal("199.00"),
            "is_active": False,
        },
    )

    customer, _ = Customer.objects.get_or_create(
        email="sam@example.com",
        defaults={"full_name": "Sam Customer", "is_vip": True},
    )
    order, _ = Order.objects.get_or_create(
        reference="ORD-1001",
        defaults={
            "customer": customer,
            "status": Order.Status.OPEN,
        },
    )
    product = Product.objects.get(sku="NW-KEY-01")
    OrderItem.objects.get_or_create(
        order=order,
        product=product,
        defaults={"quantity": 1, "unit_price": Decimal("129.00")},
    )
    Order.objects.get_or_create(
        reference="ORD-1002",
        defaults={
            "customer": customer,
            "status": Order.Status.SHIPPED,
        },
    )

    ticket, _ = Ticket.objects.get_or_create(
        external_id="TCK-42",
        defaults={
            "title": "Keyboard keycap issue",
            "email": "sam@example.com",
            "status": Ticket.Status.OPEN,
        },
    )
    TicketNote.objects.get_or_create(
        ticket=ticket,
        body="Replacement keycap requested.",
    )
    Ticket.objects.get_or_create(
        external_id="TCK-43",
        defaults={
            "title": "Shipping status request",
            "email": "ops@example.com",
            "status": Ticket.Status.PENDING,
        },
    )

    report, _ = Report.objects.get_or_create(
        slug="weekly-sales",
        defaults={"title": "Weekly Sales", "is_published": True},
    )
    ReportSnapshot.objects.get_or_create(
        report=report,
        created_by=admin_user,
        defaults={"summary": "Strong accessory sales this week."},
    )

    action = "Created" if created else "Updated"
    print(f"{action} demo superuser: admin / admin")
    print("Bootstrap complete.")


if __name__ == "__main__":
    bootstrap()
