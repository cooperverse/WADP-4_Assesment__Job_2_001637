from django.contrib.auth.models import User
from django.db import transaction

from .models import Appointment, Doctor, Patient


class ClinicDAO:
    @staticmethod
    def username_exists(username):
        return User.objects.filter(username__iexact=username).exists()

    @staticmethod
    @transaction.atomic
    def create_patient(username, password, first_name, email, phone, age, gender, address):
        user = User.objects.create_user(
            username=username, password=password, first_name=first_name, email=email
        )
        return Patient.objects.create(
            user=user, phone=phone, age=age, gender=gender, address=address
        )

    @staticmethod
    def get_patient(user):
        return Patient.objects.filter(user=user).first()

    @staticmethod
    def all_patients():
        return Patient.objects.select_related('user').order_by('user__username')

    @staticmethod
    def delete_patient(patient_id):
        patient = Patient.objects.filter(pk=patient_id).first()
        if patient is None:
            return False
        patient.user.delete()
        return True

    @staticmethod
    def all_doctors():
        return Doctor.objects.all()

    @staticmethod
    def get_doctor(doctor_id):
        return Doctor.objects.filter(pk=doctor_id).first()

    @staticmethod
    def search_doctors(name='', specialization=''):
        return Doctor.objects.search(name, specialization)

    @staticmethod
    def doctors_in_department(department):
        return Doctor.objects.in_department(department)

    @staticmethod
    def create_appointment(patient, doctor, appointment_date, problem):
        return Appointment.objects.create(
            patient=patient, doctor=doctor,
            appointment_date=appointment_date, problem=problem,
        )

    @staticmethod
    def appointments_for_patient(patient):
        return Appointment.objects.for_patient(patient).select_related('doctor')

    @staticmethod
    def all_appointments():
        return Appointment.objects.select_related('patient__user', 'doctor')

    @staticmethod
    def update_status(appointment_id, status):
        return Appointment.objects.filter(pk=appointment_id).update(status=status) > 0

    @staticmethod
    def cancel_for_patient(patient, appointment_id):
        return Appointment.objects.filter(
            pk=appointment_id, patient=patient, status='Pending'
        ).update(status='Cancelled') > 0

    @staticmethod
    def delete_appointment(appointment_id):
        deleted, _ = Appointment.objects.filter(pk=appointment_id).delete()
        return deleted > 0
