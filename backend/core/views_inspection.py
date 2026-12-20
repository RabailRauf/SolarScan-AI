# S2-2: Inspection create / list / detail API views
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.generics import ListCreateAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models_inspection import Inspection
from .permissions import IsOwnerOrAdmin, OwnershipQuerysetMixin
from .serializers_inspection import InspectionCreateSerializer, InspectionSerializer


class InspectionListCreateView(OwnershipQuerysetMixin, ListCreateAPIView):
    queryset = Inspection.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return InspectionCreateSerializer
        return InspectionSerializer

    def create(self, request, *args, **kwargs):
        serializer = InspectionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inspection = serializer.save(owner=request.user)
        return Response(InspectionSerializer(inspection).data,
                        status=status.HTTP_201_CREATED)


class InspectionDetailView(RetrieveAPIView):
    queryset = Inspection.objects.all()
    serializer_class = InspectionSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]
    lookup_field = 'reference'
class InspectionAnalyzePlaceholderView(APIView):
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def post(self, request, reference):
        inspection = get_object_or_404(
            Inspection,
            reference=reference
        )
        self.check_object_permissions(request, inspection)

        return Response(
            {'detail': 'Image analysis will be available in Sprint 3.'},
            status=status.HTTP_501_NOT_IMPLEMENTED
        )