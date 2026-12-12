from django.contrib.auth.models import User
from django.db import models


class DoctorManager(models.Manager):
    def available(self):
        return self.filter(available=True)

    def in_department(self, department):
        return self.filter(department__iexact=department)

    def search(self, name='', specialization=''):
        return self.filter(name__icontains=name, specialization__icontains=specialization)


class AppointmentManager(models.Manager):
    def pending(self):
        return self.filter(status='Pending')

    def for_patient(self, patient):
        return self.filter(patient=patient)


class Doctor(models.Model):
    DEPARTMENT_CHOICES = [
        ('Medicine Department', 'Medicine Department'),
        ('Child Care Department', 'Child Care Department'),
    ]

    name = models.CharField(max_length=100)
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    specialization = models.CharField(max_length=50)
    joining_date = models.DateField()
    fee = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)

    objects = DoctorManager()

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Patient(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient')
    phone = models.CharField(max_length=11)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Appointment(models.Model):
    STATUS_CHOICES = [('Pending', 'Pending'), ('Approved', 'Approved'), ('Cancelled', 'Cancelled')]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    problem = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    objects = AppointmentManager()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.patient} - {self.doctor} - {self.appointment_date}'
