# S2-4: Consent API + submission guard used by the analyze flow (PB-056)
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models_inspection import ConsentRecord, Inspection
from .permissions import IsOwnerOrAdmin
from .serializers_inspection import ConsentSerializer


def has_consent(inspection):
    record = getattr(inspection, 'consent', None)
    return bool(record and record.agreed)


def require_consent(inspection):
    # Guard: analysis must not run until the user has agreed to the consent.
    if not has_consent(inspection):
        raise PermissionDenied('Consent is required before analysis can start. '
                               'Please agree to the consent first.')


class ConsentView(APIView):
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def post(self, request, reference):
        inspection = Inspection.objects.get(reference=reference)
        self.check_object_permissions(request, inspection)
        agreed = request.data.get('agreed') is True
        if not agreed:
            return Response({'detail': 'Please tick the consent box to continue.'},
                            status=status.HTTP_400_BAD_REQUEST)
        record, _created = ConsentRecord.objects.update_or_create(
            inspection=inspection,
            defaults={'user': request.user, 'agreed': True},
        )
        return Response(ConsentSerializer(record).data, status=status.HTTP_200_OK)
