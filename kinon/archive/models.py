from django.db import models
from django.contrib.auth.models import User


class ArchiveFile(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='archives')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    uploaded_file = models.FileField(upload_to='archives/')
    created_at = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Contact from {self.name} <{self.email}>: {self.subject[:40]}"

