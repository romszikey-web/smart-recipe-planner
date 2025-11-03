from django import forms 
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = (
            'email',
            'first_name',
            'last_name',
            'dietary_preference',
            'profile_picture',
            'password1',
            'password2'
        )

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="Email")

    class Meta:
        model = User
        fields = ('email', 'password')

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'dietary_preference', 'profile_picture']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name'
            }),
            'email': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email Address'
            }),
            'dietary_preference': forms.Select(attrs={
                'class': 'form-control',
            }),
            'profile_picture': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }
        labels = {
            'dietary_preference': 'Dietary Preference',
            'profile_picture': 'Profiel Picture'
        }
        def clean_email(self):
            email = self.cleaned_data.get('email')
            if User.objects.exclude(pk=self.instance.pk).filter(email=email):
                raise forms.ValidationError('This email is already in use.')
            return email
        
        def clean_first_name(self):
            first_name = self.cleaned_data.get('first_name')
            if len(first_name) < 2:
                raise forms.ValidationError('First name must be at least 2 characters long.')
            return first_name
        
        def clean_last_name(self):
            last_name = self.cleaned_data.get('first_name')
            if len(last_name) < 2:
                raise forms.ValidationError('First name must be at least 2 characters long.')
            return last_name