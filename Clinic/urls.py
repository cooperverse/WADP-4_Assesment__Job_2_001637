from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import LoginForm

app_name = 'clinic'

urlpatterns = [
    path('', views.home, name='home'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('department/<str:dept_name>/', views.department, name='department'),
    path('doctor/<int:doctor_id>/', views.doctor_detail, name='doctor_detail'),
    path('enquiry/', views.enquiry, name='enquiry'),
    path('about/', views.about, name='about'),

    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(
        template_name='Clinic/login.html',
        authentication_form=LoginForm,
        redirect_authenticated_user=True,
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('appointment/request/', views.appointment_request, name='appointment_request'),
    path('appointment/mine/', views.my_appointments, name='my_appointments'),
    path('appointment/<int:appointment_id>/cancel/', views.appointment_cancel, name='appointment_cancel'),

    path('staff/appointments/', views.staff_appointments, name='staff_appointments'),
    path('staff/appointments/<int:appointment_id>/status/', views.appointment_status, name='appointment_status'),
    path('staff/patients/', views.patient_list, name='patient_list'),
    path('staff/patients/<int:patient_id>/delete/', views.patient_delete, name='patient_delete'),

    path('manage/doctors/', views.DoctorManageListView.as_view(), name='doctor_manage'),
    path('manage/doctors/add/', views.DoctorCreateView.as_view(), name='doctor_add'),
    path('manage/doctors/<int:pk>/edit/', views.DoctorUpdateView.as_view(), name='doctor_edit'),
    path('manage/doctors/<int:pk>/delete/', views.DoctorDeleteView.as_view(), name='doctor_delete'),
]
