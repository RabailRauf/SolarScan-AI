# S1-3 + S1-6: Custom user model with role field (OWNER / TECHNICIAN / ADMIN)
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_OWNER = 'OWNER'
    ROLE_TECHNICIAN = 'TECHNICIAN'
    ROLE_ADMIN = 'ADMIN'
    ROLE_CHOICES = [
        (ROLE_OWNER, 'Solar Panel Owner'),
        (ROLE_TECHNICIAN, 'Technician'),
        (ROLE_ADMIN, 'Admin'),
    ]

    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_OWNER)

    def __str__(self):
        return f'{self.email} ({self.role})'
from .models_inspection import Inspection, InspectionImage, ConsentRecord