from django import forms
from .models import Car
from carrentalapp.models import Bookingform


from django.contrib.auth.models import User

class SignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match")




class LoginForm(forms.Form):
    username = forms.CharField(max_length=150, required=True)
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Enter password'}), required=True)
    class Meta:
        model = User
        fields = ['username','password']



from .models import ContactMessage

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['fullname', 'email', 'subject', 'message']

class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = ['name', 'model', 'image', 'rating', 'delivery', 'distance', 'price', 'fee', 'host']


from django import forms
from .models import Bookingform

class BookingForm(forms.ModelForm):
    class Meta:
        model = Bookingform
        fields = ["name", "phone", "email", "pickup_time", "dropoff_time", "car"]

        widgets = {
            "pickup_time": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "dropoff_time": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your name"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Phone number"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email address"}),
            "car": forms.Select(attrs={"class": "form-select"}),
        }
