# S2-2: Inspection and InspectionImage database models (PB-011/012)
# Import this module from core/models.py so Django registers the models.
import uuid

from django.conf import settings
from django.db import models


def generate_reference():
    # Reference format: SS- + zero-padded fragment, e.g. SS-000123
    return 'SS-' + str(uuid.uuid4().int % 1000000).zfill(6)


def inspection_image_path(instance, filename):
    # Files are stored under media/<reference>/ as required by the upload API.
    return f'{instance.inspection.reference}/{filename}'


class Inspection(models.Model):
    PATHWAY_RGB = 'RGB'
    PATHWAY_THERMAL = 'THERMAL'
    PATHWAY_BOTH = 'BOTH'
    PATHWAY_CHOICES = [
        (PATHWAY_RGB, 'RGB'),
        (PATHWAY_THERMAL, 'Thermal'),
        (PATHWAY_BOTH, 'Both'),
    ]

    STATUS_CHOICES = [
        ('RECEIVED', 'Received'),
        ('PROCESSING', 'Processing'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    reference = models.CharField(max_length=12, unique=True, default=generate_reference, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='inspections')
    pathway = models.CharField(max_length=10, choices=PATHWAY_CHOICES)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='RECEIVED')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'core'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.reference} ({self.pathway}, {self.status})'


class InspectionImage(models.Model):
    MODALITY_CHOICES = [
        ('RGB', 'RGB'),
        ('THERMAL', 'Thermal'),
    ]

    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name='images')
    file = models.ImageField(upload_to=inspection_image_path)
    modality = models.CharField(max_length=10, choices=MODALITY_CHOICES)
    index_number = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'core'
        ordering = ['index_number', 'id']

    def __str__(self):
        return f'{self.inspection.reference} #{self.index_number} ({self.modality})'


class ConsentRecord(models.Model):
    # S2-4: One consent record per inspection (PB-056)
    inspection = models.OneToOneField(Inspection, on_delete=models.CASCADE, related_name='consent')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    agreed = models.BooleanField(default=False)
    agreed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'core'

    def __str__(self):
        return f'Consent for {self.inspection.reference}: {self.agreed}'
