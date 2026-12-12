from datetime import date

from django.core.management.base import BaseCommand
from django.db.models import Avg, Count, Max, Q

from Clinic.models import Doctor


class Command(BaseCommand):
    help = 'Shows create, read, update, delete, queries and manager methods on Doctor'

    def handle(self, *args, **options):
        self.stdout.write('--- CREATE ---')
        doctor = Doctor.objects.create(
            name='Dr. Demo Person', department='Medicine Department',
            specialization='Heart', joining_date=date(2024, 1, 1), fee=1200, available=True,
        )
        self.stdout.write(str(doctor.pk) + ' ' + doctor.name)

        self.stdout.write('--- READ ---')
        self.stdout.write(str(Doctor.objects.all()))
        self.stdout.write(str(Doctor.objects.get(pk=doctor.pk)))

        self.stdout.write('--- UPDATE ---')
        doctor.fee = 1500
        doctor.save()
        Doctor.objects.filter(pk=doctor.pk).update(available=False)
        doctor.refresh_from_db()
        self.stdout.write(str(doctor.fee) + ' available=' + str(doctor.available))

        self.stdout.write('--- QUERIES ---')
        self.stdout.write('filter fee>=900: ' + str(Doctor.objects.filter(fee__gte=900)))
        self.stdout.write('exclude unavailable: ' + str(Doctor.objects.exclude(available=False)))
        self.stdout.write('order by fee desc: ' + str(Doctor.objects.order_by('-fee')))
        self.stdout.write('Q medicine or eye: ' + str(
            Doctor.objects.filter(Q(department__startswith='Medicine') | Q(specialization='Eye'))))
        self.stdout.write('count: ' + str(Doctor.objects.count()))
        self.stdout.write('aggregate: ' + str(Doctor.objects.aggregate(avg=Avg('fee'), top=Max('fee'))))
        self.stdout.write('per department: ' + str(
            list(Doctor.objects.values('department').annotate(total=Count('id')))))
        self.stdout.write('names: ' + str(list(Doctor.objects.values_list('name', flat=True))))

        self.stdout.write('--- MODEL MANAGER ---')
        self.stdout.write('available(): ' + str(Doctor.objects.available()))
        self.stdout.write('in_department(): ' + str(Doctor.objects.in_department('child care department')))
        self.stdout.write('search(): ' + str(Doctor.objects.search(name='dr', specialization='skin')))

        self.stdout.write('--- DELETE ---')
        doctor.delete()
        self.stdout.write('left: ' + str(Doctor.objects.count()))
