from django import forms
from .models import WellnestUser


class SignupForm(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        'class': 'form-input', 'placeholder': 'Your name', 'autocomplete': 'name'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-input', 'placeholder': 'Email address', 'autocomplete': 'email'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-input', 'placeholder': 'Create a password', 'autocomplete': 'new-password'
    }))
    role = forms.ChoiceField(choices=[('mother', 'Mother'), ('family', 'Family Member')],
                             widget=forms.HiddenInput(), initial='mother')
    mother_email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={
        'class': 'form-input', 'placeholder': "Mother's email address"
    }))

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if WellnestUser.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get('role')
        mother_email = cleaned.get('mother_email', '').strip()
        if role == 'family' and not mother_email:
            raise forms.ValidationError("Please enter your mother's email to link accounts.")
        if role == 'family' and mother_email:
            if not WellnestUser.objects.filter(email=mother_email, role='mother').exists():
                raise forms.ValidationError("No mother account found with that email.")
        return cleaned


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-input', 'placeholder': 'Email address', 'autocomplete': 'email'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-input', 'placeholder': 'Password', 'autocomplete': 'current-password'
    }))
