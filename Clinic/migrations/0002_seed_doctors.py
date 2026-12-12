from datetime import date

from django.db import migrations


def add_doctors(apps, schema_editor):
    Doctor = apps.get_model('Clinic', 'Doctor')
    rows = [
        ('Dr. Rafiq Ahmed', 'Medicine Department', 'Medicine', date(2016, 5, 1), 800, True),
        ('Dr. Salma Begum', 'Medicine Department', 'Skin', date(2019, 8, 15), 1000, False),
        ('Dr. Tanvir Hasan', 'Child Care Department', 'Child', date(2014, 1, 10), 900, True),
        ('Dr. Nusrat Jahan', 'Child Care Department', 'Eye', date(2021, 3, 20), 700, True),
    ]
    for name, department, specialization, joining_date, fee, available in rows:
        Doctor.objects.create(
            name=name, department=department, specialization=specialization,
            joining_date=joining_date, fee=fee, available=available,
        )


def remove_doctors(apps, schema_editor):
    apps.get_model('Clinic', 'Doctor').objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('Clinic', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_doctors, remove_doctors),
    ]
