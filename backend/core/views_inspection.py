# S2-2: Inspection create / list / detail API views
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
