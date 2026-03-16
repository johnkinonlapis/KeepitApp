from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ArchiveFile
from .models import ContactMessage


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")


class ArchiveFileForm(forms.ModelForm):
    class Meta:
        model = ArchiveFile
        fields = ("title", "description", "uploaded_file")


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5}),
        }

