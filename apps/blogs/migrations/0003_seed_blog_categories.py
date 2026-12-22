from django.db import migrations


DEFAULT_CATEGORIES = [
    ("Engineering", "engineering"),
    ("UI/UX Design", "ui-ux-design"),
    ("AI & Innovation", "ai-innovation"),
    ("Cloud & DevOps", "cloud-devops"),
    ("Cybersecurity", "cybersecurity"),
]


def seed_blog_categories(apps, schema_editor):
    BlogCategory = apps.get_model("blogs", "BlogCategory")
    for name, slug in DEFAULT_CATEGORIES:
        BlogCategory.objects.get_or_create(
            slug=slug,
            defaults={"name": name},
        )


class Migration(migrations.Migration):

    dependencies = [
        ("blogs", "0002_blog_author_role_blog_detail_title_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_blog_categories, migrations.RunPython.noop),
    ]
