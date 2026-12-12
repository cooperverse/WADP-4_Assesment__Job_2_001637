import datetime

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .dao import ClinicDAO
from .models import Appointment, Doctor, Patient


class PhoneInput(forms.TextInput):
    def __init__(self, attrs=None):
        base = {'placeholder': '01XXXXXXXXX', 'maxlength': '11'}
        if attrs:
            base.update(attrs)
        super().__init__(attrs=base)


class DatePickerInput(forms.DateInput):
    input_type = 'date'

    def __init__(self, attrs=None):
        super().__init__(attrs=attrs, format='%Y-%m-%d')


class PhoneField(forms.CharField):
    widget = PhoneInput

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('min_length', 11)
        kwargs.setdefault('max_length', 11)
        super().__init__(*args, **kwargs)

    def clean(self, value):
        value = super().clean(value)
        if value and not (value.isdigit() and value.startswith('01')):
            raise forms.ValidationError('Phone must be 11 digits and start with 01.')
        return value


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = 'form-check-input'
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = 'form-select'
            else:
                widget.attrs['class'] = 'form-control'


class LoginForm(BootstrapMixin, AuthenticationForm):
    pass


class RegisterForm(BootstrapMixin, forms.Form):
    username = forms.CharField(max_length=30)
    first_name = forms.CharField(max_length=50, label='Full name')
    email = forms.EmailField()
    password = forms.CharField(min_length=6, widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    phone = PhoneField()
    age = forms.IntegerField(min_value=1, max_value=120)
    gender = forms.ChoiceField(choices=Patient.GENDER_CHOICES)
    address = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 2}))

    def clean_username(self):
        username = self.cleaned_data['username']
        if ClinicDAO.username_exists(username):
            raise forms.ValidationError('This username is already taken.')
        return username

    def clean(self):
        data = super().clean()
        if data.get('password') and data.get('password') != data.get('confirm_password'):
            self.add_error('confirm_password', 'Passwords do not match.')
        return data

    def save(self):
        data = self.cleaned_data
        return ClinicDAO.create_patient(
            username=data['username'],
            password=data['password'],
            first_name=data['first_name'],
            email=data['email'],
            phone=data['phone'],
            age=data['age'],
            gender=data['gender'],
            address=data['address'],
        )


class EnquiryForm(BootstrapMixin, forms.Form):
    name = forms.CharField(max_length=100)
    phone = PhoneField()
    doctor = forms.ModelChoiceField(queryset=Doctor.objects.all())
    message = forms.CharField(widget=forms.Textarea(attrs={'rows': 4}))


class DoctorForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'department', 'specialization', 'joining_date', 'fee', 'available']
        widgets = {'joining_date': DatePickerInput()}

    def clean_fee(self):
        fee = self.cleaned_data['fee']
        if fee <= 0:
            raise forms.ValidationError('Fee must be greater than zero.')
        return fee


class AppointmentForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'problem']
        widgets = {
            'appointment_date': DatePickerInput(),
            'problem': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.available()
        self.fields['appointment_date'].widget.attrs['min'] = str(datetime.date.today())

    def clean_appointment_date(self):
        chosen = self.cleaned_data['appointment_date']
        if chosen < datetime.date.today():
            raise forms.ValidationError('Appointment date cannot be in the past.')
        return chosen
