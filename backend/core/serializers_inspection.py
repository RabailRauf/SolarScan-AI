# S2-2: Serializers for inspections and their images
from rest_framework import serializers

from .models_inspection import ConsentRecord, Inspection, InspectionImage


class InspectionImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InspectionImage
        fields = ['id', 'file', 'modality', 'index_number', 'uploaded_at']


class InspectionSerializer(serializers.ModelSerializer):
    images = InspectionImageSerializer(many=True, read_only=True)
    owner_email = serializers.ReadOnlyField(source='owner.email')

    class Meta:
        model = Inspection
        fields = ['reference', 'owner_email', 'pathway', 'status', 'images',
                  'created_at', 'updated_at']
        read_only_fields = ['reference', 'status', 'created_at', 'updated_at']


class InspectionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inspection
        fields = ['pathway']

    def validate_pathway(self, value):
        if value not in ['RGB', 'THERMAL', 'BOTH']:
            raise serializers.ValidationError('Pathway must be RGB, THERMAL or BOTH.')
        return value


class ConsentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConsentRecord
        fields = ['agreed', 'agreed_at']
