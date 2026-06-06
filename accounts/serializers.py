"""
accounts/serializers.py
"""
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password
from .models import User, EmployerProfile, JobSeekerProfile


# ─── JWT Custom Claims ────────────────────────────────────────────────────────
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token              = super().get_token(user)
        token['full_name'] = user.full_name
        token['role']      = user.role
        token['email']     = user.email
        return token


# ─── Registration ─────────────────────────────────────────────────────────────
class RegisterSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label='Confirm Password')

    class Meta:
        model  = User
        fields = ['email', 'full_name', 'role', 'phone', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password2'):
            raise serializers.ValidationError({'password': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        # Auto-create profile based on role
        if user.role == 'employer':
            EmployerProfile.objects.create(user=user, company_name=f"{user.full_name}'s Company")
        elif user.role == 'job_seeker':
            JobSeekerProfile.objects.create(user=user)
        return user


# ─── Employer Profile ─────────────────────────────────────────────────────────
class EmployerProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = EmployerProfile
        fields = '__all__'
        read_only_fields = ['user']


# ─── Job Seeker Profile ───────────────────────────────────────────────────────
class JobSeekerProfileSerializer(serializers.ModelSerializer):
    skills_list = serializers.ReadOnlyField()

    class Meta:
        model  = JobSeekerProfile
        fields = '__all__'
        read_only_fields = ['user']


# ─── User Detail ─────────────────────────────────────────────────────────────
class UserSerializer(serializers.ModelSerializer):
    employer_profile = EmployerProfileSerializer(read_only=True)
    seeker_profile   = JobSeekerProfileSerializer(read_only=True)

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'full_name', 'role', 'phone',
            'profile_pic', 'bio', 'date_joined',
            'employer_profile', 'seeker_profile'
        ]
        read_only_fields = ['date_joined']


# ─── Change Password ──────────────────────────────────────────────────────────
class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value

    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
