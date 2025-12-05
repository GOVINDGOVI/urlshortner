from django import forms
from .models import URL
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class URLForm(forms.ModelForm):
    class Meta:
        model = URL
        fields = ['title', 'original_url']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Enter title'}),
            'original_url': forms.URLInput(attrs={'placeholder': 'https://example.com'}),
        }

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
