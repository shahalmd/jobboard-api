"""
applications/serializers.py
"""
from rest_framework import serializers
from .models import Application, Interview
from jobs.serializers import JobListSerializer
from accounts.serializers import UserSerializer


class InterviewSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Interview
        fields = '__all__'
        read_only_fields = ['created_at']


class ApplicationCreateSerializer(serializers.ModelSerializer):
    """Used when a job seeker submits an application."""
    class Meta:
        model  = Application
        fields = ['job', 'cover_letter', 'resume']

    def validate_job(self, job):
        if job.status != 'active':
            raise serializers.ValidationError('This job is no longer accepting applications.')
        return job

    def validate(self, attrs):
        user = self.context['request'].user
        if Application.objects.filter(applicant=user, job=attrs['job']).exists():
            raise serializers.ValidationError('You have already applied for this job.')
        return attrs


class ApplicationListSerializer(serializers.ModelSerializer):
    """Compact view for lists."""
    job_title    = serializers.CharField(source='job.title', read_only=True)
    company_name = serializers.SerializerMethodField()
    applicant_name = serializers.CharField(source='applicant.full_name', read_only=True)

    class Meta:
        model  = Application
        fields = [
            'id', 'job', 'job_title', 'company_name',
            'applicant_name', 'status', 'applied_at', 'updated_at',
        ]

    def get_company_name(self, obj):
        try:
            return obj.job.employer.employer_profile.company_name
        except Exception:
            return obj.job.employer.full_name


class ApplicationDetailSerializer(serializers.ModelSerializer):
    """Full detail view with nested info."""
    job_info       = JobListSerializer(source='job',       read_only=True)
    applicant_info = UserSerializer(source='applicant',    read_only=True)
    interviews     = InterviewSerializer(many=True,        read_only=True)

    class Meta:
        model  = Application
        fields = '__all__'
        read_only_fields = ['applicant', 'applied_at', 'updated_at']


class ApplicationStatusUpdateSerializer(serializers.ModelSerializer):
    """Employer updates the application status + notes."""
    class Meta:
        model  = Application
        fields = ['status', 'employer_notes']
