from django.db import migrations


DEFAULT_SERVICES = [
    ("Engineering", "engineering", 1),
    ("UI/UX Design", "ui-ux-design", 2),
    ("AI & Innovation", "ai-innovation", 3),
    ("Cloud & DevOps", "cloud-devops", 4),
    ("Cybersecurity", "cybersecurity", 5),
]


def seed_services(apps, schema_editor):
    ServiceCategory = apps.get_model("services", "ServiceCategory")
    Service = apps.get_model("services", "Service")

    category, _ = ServiceCategory.objects.get_or_create(
        slug="core-services",
        defaults={"name": "Core Services"},
    )

    for title, slug, order in DEFAULT_SERVICES:
        Service.objects.get_or_create(
            slug=slug,
            defaults={
                "category": category,
                "title": title,
                "description": f"<p>{title} services.</p>",
                "display_order": order,
                "is_published": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("services", "0003_alter_service_content_alter_service_description"),
    ]

    operations = [
        migrations.RunPython(seed_services, migrations.RunPython.noop),
    ]
