from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.core.validators import EmailValidator
from .models import Patient, Doctor, Mapping

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    Validates email uniqueness and password strength.
    """
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(validators=[EmailValidator()])

    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'password', 'password_confirm']

    def validate(self, data):
        """
        Validate that passwords match and email is unique.
        """
        if data.get('password') != data.pop('password_confirm', None):
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({'email': 'Email already registered.'})
        
        return data

    def create(self, validated_data):
        """
        Create and return a new user with hashed password.
        """
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            name=validated_data['name']
        )
        return user


class PatientSerializer(serializers.ModelSerializer):
    """
    Serializer for Patient model.
    Includes creator information and comprehensive validation.
    """
    created_by_name = serializers.CharField(source='created_by.name', read_only=True)
    doctors = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Patient
        fields = ['id', 'name', 'age', 'medical_history', 'created_by', 'created_by_name', 'doctors']
        read_only_fields = ['created_by', 'id']

    def validate_age(self, value):
        """
        Validate that age is within reasonable bounds.
        """
        if value < 0:
            raise serializers.ValidationError('Age cannot be negative.')
        if value > 150:
            raise serializers.ValidationError('Age must be less than 150.')
        return value

    def validate_name(self, value):
        """
        Validate that name is not empty and has reasonable length.
        """
        if not value or not value.strip():
            raise serializers.ValidationError('Name cannot be empty.')
        if len(value) > 255:
            raise serializers.ValidationError('Name cannot exceed 255 characters.')
        return value

    def get_doctors(self, obj):
        """
        Get all doctors assigned to this patient.
        """
        doctors = Doctor.objects.filter(mapping__patient=obj)
        return DoctorSerializer(doctors, many=True).data


class DoctorSerializer(serializers.ModelSerializer):
    """
    Serializer for Doctor model.
    Includes patient assignments.
    """
    patients = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Doctor
        fields = ['id', 'name', 'specialization', 'patients']
        read_only_fields = ['id']

    def validate_name(self, value):
        """
        Validate that name is not empty.
        """
        if not value or not value.strip():
            raise serializers.ValidationError('Doctor name cannot be empty.')
        if len(value) > 255:
            raise serializers.ValidationError('Name cannot exceed 255 characters.')
        return value

    def validate_specialization(self, value):
        """
        Validate that specialization is not empty.
        """
        if not value or not value.strip():
            raise serializers.ValidationError('Specialization cannot be empty.')
        if len(value) > 255:
            raise serializers.ValidationError('Specialization cannot exceed 255 characters.')
        return value

    def get_patients(self, obj):
        """
        Get all patients assigned to this doctor.
        """
        patients = Patient.objects.filter(mapping__doctor=obj)
        return PatientSerializer(patients, many=True).data


class MappingSerializer(serializers.ModelSerializer):
    """
    Serializer for Patient-Doctor Mapping.
    Handles assignment of doctors to patients with validation.
    """
    patient_name = serializers.CharField(source='patient.name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.name', read_only=True)
    doctor_specialization = serializers.CharField(source='doctor.specialization', read_only=True)

    class Meta:
        model = Mapping
        fields = ['id', 'patient', 'doctor', 'patient_name', 'doctor_name', 'doctor_specialization']
        read_only_fields = ['id']

    def validate(self, data):
        """
        Validate that patient and doctor exist and mapping doesn't already exist.
        """
        patient = data.get('patient')
        doctor = data.get('doctor')

        if not Patient.objects.filter(id=patient.id).exists():
            raise serializers.ValidationError({'patient': 'Patient does not exist.'})

        if not Doctor.objects.filter(id=doctor.id).exists():
            raise serializers.ValidationError({'doctor': 'Doctor does not exist.'})

        if Mapping.objects.filter(patient=patient, doctor=doctor).exists():
            raise serializers.ValidationError('This doctor is already assigned to this patient.')

        return data
