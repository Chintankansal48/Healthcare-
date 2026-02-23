from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.db import transaction
from .models import Patient, Doctor, Mapping, User
from .serializers import RegisterSerializer, PatientSerializer, DoctorSerializer, MappingSerializer


class RegisterView(generics.CreateAPIView):
    """
    Register a new user with email, name, and password.
    """
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except ValueError as e:
            raise ValidationError({'detail': str(e)})


class PatientListCreateView(generics.ListCreateAPIView):
    """
    Get all patients created by authenticated user or create a new patient.
    """
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Patient.objects.all()

    def perform_create(self, serializer):
        serializer.save(created_by_id=1)  # For demo purposes
    
    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except Exception as e:
            return Response(
                {'error': 'Patient creation failed', 'details': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get, update, or delete a specific patient.
    """
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Patient.objects.all()
    
    def get_object(self):
        obj = super().get_object()
        return obj


class DoctorListCreateView(generics.ListCreateAPIView):
    """
    Get all doctors or create a new doctor.
    """
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Get, update, or delete a specific doctor.
    """
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]


class MappingListCreateView(generics.ListCreateAPIView):
    """
    Get all patient-doctor mappings or create a new mapping.
    """
    serializer_class = MappingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Mapping.objects.all()
    
    @transaction.atomic
    def perform_create(self, serializer):
        serializer.save()


class MappingByPatientView(generics.ListAPIView):
    """
    Get all doctors assigned to a specific patient.
    """
    serializer_class = MappingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        patient_id = self.kwargs['patient_id']
        return Mapping.objects.filter(patient_id=patient_id)


class MappingDeleteView(generics.DestroyAPIView):
    """
    Delete a patient-doctor mapping (remove doctor from patient).
    """
    queryset = Mapping.objects.all()
    serializer_class = MappingSerializer
    permission_classes = [permissions.IsAuthenticated]


