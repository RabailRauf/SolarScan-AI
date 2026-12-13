# S2-7 + S2-9: Image upload API for RGB and thermal, with modality binding (PB-014/017/022/023)
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .image_validation import validate_image_file
from .models_inspection import Inspection, InspectionImage
from .permissions import IsOwnerOrAdmin
from .serializers_inspection import InspectionImageSerializer

ALLOWED_MODALITIES = {
    'RGB': ['RGB'],
    'THERMAL': ['THERMAL'],
    'BOTH': ['RGB', 'THERMAL'],
}


class ImageUploadView(APIView):
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def post(self, request, reference):
        inspection = Inspection.objects.get(reference=reference)
        self.check_object_permissions(request, inspection)

        uploaded_file = request.FILES.get('file')
        modality = (request.data.get('modality') or '').upper()
        if uploaded_file is None:
            return Response({'file': ['Please choose an image file.']},
                            status=status.HTTP_400_BAD_REQUEST)
        if modality not in ['RGB', 'THERMAL']:
            return Response({'modality': ['Modality must be RGB or THERMAL.']},
                            status=status.HTTP_400_BAD_REQUEST)
        if modality not in ALLOWED_MODALITIES[inspection.pathway]:
            return Response({'modality': [f'This inspection uses the {inspection.pathway} pathway, '
                                           f'so a {modality} image cannot be added.']},
                            status=status.HTTP_400_BAD_REQUEST)

        error = validate_image_file(uploaded_file)
        if error:
            return Response({'file': [error]}, status=status.HTTP_400_BAD_REQUEST)

        next_index = inspection.images.filter(modality=modality).count()
        image = InspectionImage.objects.create(
            inspection=inspection,
            file=uploaded_file,
            modality=modality,
            index_number=next_index,
        )
        return Response(InspectionImageSerializer(image).data,
                        status=status.HTTP_201_CREATED)
