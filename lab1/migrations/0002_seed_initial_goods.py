from django.db import migrations


def seed_goods(apps, schema_editor):
    Good = apps.get_model("lab1", "Good")

    # Keep the learning project predictable: seed only when empty.
    if Good.objects.exists():
        return

    Good.objects.bulk_create(
        [
            Good(
                name="Жилой модуль",
                description="",
                image_url="http://localhost:9000/lab1/module.PNG",
                weight=1000,
                volume=250,
                status="active",
            ),
            Good(
                name="Провизия",
                description="",
                image_url="http://localhost:9000/lab1/provision.PNG",
                weight=1,
                volume=15,
                status="active",
            ),
            Good(
                name="Техника",
                description="",
                image_url="http://localhost:9000/lab1/tech.PNG",
                weight=100,
                volume=50,
                status="active",
            ),
            Good(
                name="Прекурсоры",
                description="",
                image_url="http://localhost:9000/lab1/precurs.PNG",
                weight=15,
                volume=7,
                status="active",
            ),
            Good(
                name="Инструменты",
                description="",
                image_url="http://localhost:9000/lab1/tools.PNG",
                weight=10,
                volume=5,
                status="active",
            ),
        ]
    )


class Migration(migrations.Migration):
    dependencies = [
        ("lab1", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_goods, reverse_code=migrations.RunPython.noop),
    ]

