from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.mail import send_mail
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods, require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .dao import ClinicDAO
from .forms import AppointmentForm, DoctorForm, EnquiryForm, RegisterForm
from .models import Doctor

staff_required = user_passes_test(lambda u: u.is_staff, login_url='clinic:login')


def notify(subject, body):
    send_mail(subject, body, settings.DEFAULT_FROM_EMAIL,
              [settings.CLINIC_RECIPIENT_EMAIL], fail_silently=True)


def home(request):
    return render(request, 'Clinic/home.html', {
        'doctors': ClinicDAO.all_doctors(),
        'departments': [c[0] for c in Doctor.DEPARTMENT_CHOICES],
    })


def doctor_list(request):
    name = request.GET.get('name', '').strip()
    specialization = request.GET.get('specialization', '').strip()
    return render(request, 'Clinic/doctor_list.html', {
        'doctors': ClinicDAO.search_doctors(name, specialization),
        'name': name,
        'specialization': specialization,
    })


def department(request, dept_name):
    doctors = ClinicDAO.doctors_in_department(dept_name)
    if not doctors.exists():
        raise Http404('Department not found')
    return render(request, 'Clinic/department.html', {
        'doctors': doctors,
        'dept_name': dept_name,
    })


def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    return render(request, 'Clinic/doctor_detail.html', {'doctor': doctor})


@require_http_methods(['GET', 'POST'])
def enquiry(request):
    form = EnquiryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        notify(
            'New enquiry from ' + data['name'],
            f"Name: {data['name']}\nPhone: {data['phone']}\n"
            f"Doctor: {data['doctor']}\nMessage: {data['message']}",
        )
        messages.success(request, 'Thank you ' + data['name'] + ', your enquiry has been received.')
        return redirect('clinic:enquiry')
    return render(request, 'Clinic/enquiry.html', {'form': form})


def about(request):
    return render(request, 'Clinic/about.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('clinic:my_appointments')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        patient = form.save()
        login(request, patient.user)
        messages.success(request, 'Your account has been created.')
        return redirect('clinic:my_appointments')
    return render(request, 'Clinic/register.html', {'form': form})


@login_required
def appointment_request(request):
    patient = ClinicDAO.get_patient(request.user)
    if patient is None:
        messages.error(request, 'Only patient accounts can request an appointment.')
        return redirect('clinic:home')
    form = AppointmentForm(request.POST or None, initial={'doctor': request.GET.get('doctor')})
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        appointment = ClinicDAO.create_appointment(
            patient, data['doctor'], data['appointment_date'], data['problem']
        )
        notify(
            'New appointment request',
            f'Patient: {patient}\nDoctor: {appointment.doctor}\n'
            f'Date: {appointment.appointment_date}\nProblem: {appointment.problem}',
        )
        messages.success(request, 'Your appointment request has been sent.')
        return redirect('clinic:my_appointments')
    return render(request, 'Clinic/appointment_form.html', {'form': form})


@login_required
def my_appointments(request):
    patient = ClinicDAO.get_patient(request.user)
    if patient is None:
        messages.error(request, 'This account is not a patient account.')
        return redirect('clinic:home')
    return render(request, 'Clinic/my_appointments.html', {
        'appointments': ClinicDAO.appointments_for_patient(patient),
        'patient': patient,
    })


@login_required
@require_POST
def appointment_cancel(request, appointment_id):
    patient = ClinicDAO.get_patient(request.user)
    if patient and ClinicDAO.cancel_for_patient(patient, appointment_id):
        messages.success(request, 'Appointment cancelled.')
    else:
        messages.error(request, 'This appointment cannot be cancelled.')
    return redirect('clinic:my_appointments')


@staff_required
def staff_appointments(request):
    return render(request, 'Clinic/staff_appointments.html', {
        'appointments': ClinicDAO.all_appointments(),
    })


@staff_required
@require_POST
def appointment_status(request, appointment_id):
    status = request.POST.get('status')
    if status in ('Pending', 'Approved', 'Cancelled') and ClinicDAO.update_status(appointment_id, status):
        messages.success(request, 'Status changed to ' + status + '.')
    else:
        messages.error(request, 'Could not change the status.')
    return redirect('clinic:staff_appointments')


@staff_required
def patient_list(request):
    return render(request, 'Clinic/patient_list.html', {'patients': ClinicDAO.all_patients()})


@staff_required
@require_POST
def patient_delete(request, patient_id):
    if ClinicDAO.delete_patient(patient_id):
        messages.success(request, 'Patient deleted.')
    else:
        messages.error(request, 'Patient not found.')
    return redirect('clinic:patient_list')


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class DoctorManageListView(StaffRequiredMixin, ListView):
    model = Doctor
    template_name = 'Clinic/doctor_manage_list.html'
    context_object_name = 'doctors'


class DoctorCreateView(StaffRequiredMixin, SuccessMessageMixin, CreateView):
    model = Doctor
    form_class = DoctorForm
    template_name = 'Clinic/doctor_form.html'
    success_url = reverse_lazy('clinic:doctor_manage')
    success_message = 'Doctor added.'


class DoctorUpdateView(StaffRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Doctor
    form_class = DoctorForm
    template_name = 'Clinic/doctor_form.html'
    success_url = reverse_lazy('clinic:doctor_manage')
    success_message = 'Doctor updated.'


class DoctorDeleteView(StaffRequiredMixin, SuccessMessageMixin, DeleteView):
    model = Doctor
    template_name = 'Clinic/doctor_confirm_delete.html'
    success_url = reverse_lazy('clinic:doctor_manage')
    success_message = 'Doctor deleted.'
