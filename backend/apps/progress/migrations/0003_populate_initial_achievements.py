from django.db import migrations


def populate_achievements(apps, schema_editor):
    Achievement = apps.get_model("progress", "Achievement")
    if not Achievement.objects.filter(condition__type="first_lesson").exists():
        Achievement.objects.create(
            title="Первый урок",
            description="Завершите свой первый урок.",
            icon="first_lesson",
            condition={"type": "first_lesson"},
        )
    if not Achievement.objects.filter(condition__type="first_course").exists():
        Achievement.objects.create(
            title="Первый курс",
            description="Запишитесь на первый курс.",
            icon="first_course",
            condition={"type": "first_course"},
        )


def reverse_achievements(apps, schema_editor):
    Achievement = apps.get_model("progress", "Achievement")
    Achievement.objects.filter(condition__type="first_lesson").delete()
    Achievement.objects.filter(condition__type="first_course").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("progress", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(populate_achievements, reverse_achievements),
    ]
