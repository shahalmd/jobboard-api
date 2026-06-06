"""
jobs/serializers.py
"""
from rest_framework import serializers
from .models import Job, Category, SavedJob
from accounts.serializers import UserSerializer


class CategorySerializer(serializers.ModelSerializer):
    job_count = serializers.SerializerMethodField()

    class Meta:
        model  = Category
        fields = ['id', 'name', 'slug', 'job_count']

    def get_job_count(self, obj):
        return obj.jobs.filter(status='active').count()


class JobListSerializer(serializers.ModelSerializer):
    """Compact serializer for listing jobs."""
    employer_name    = serializers.CharField(source='employer.full_name', read_only=True)
    company_name     = serializers.SerializerMethodField()
    category_name    = serializers.CharField(source='category.name', read_only=True)
    salary_range     = serializers.ReadOnlyField()
    application_count = serializers.SerializerMethodField()

    class Meta:
        model  = Job
        fields = [
            'id', 'title', 'employer_name', 'company_name',
            'category_name', 'job_type', 'experience', 'location',
            'is_remote', 'salary_range', 'status', 'vacancies',
            'deadline', 'posted_at', 'views', 'application_count',
        ]

    def get_company_name(self, obj):
        try:
            return obj.employer.employer_profile.company_name
        except Exception:
            return obj.employer.full_name

    def get_application_count(self, obj):
        return obj.applications.count()


class JobDetailSerializer(serializers.ModelSerializer):
    """Full serializer for job detail / create / update."""
    employer_info    = serializers.SerializerMethodField(read_only=True)
    category_name    = serializers.CharField(source='category.name', read_only=True)
    salary_range     = serializers.ReadOnlyField()
    skills_list      = serializers.ReadOnlyField()
    application_count = serializers.SerializerMethodField()

    class Meta:
        model  = Job
        fields = '__all__'
        read_only_fields = ['employer', 'posted_at', 'updated_at', 'views']

    def get_employer_info(self, obj):
        try:
            ep = obj.employer.employer_profile
            return {
                'id':           obj.employer.id,
                'full_name':    obj.employer.full_name,
                'company_name': ep.company_name,
                'industry':     ep.industry,
                'location':     ep.location,
                'website':      ep.company_website,
            }
        except Exception:
            return {'id': obj.employer.id, 'full_name': obj.employer.full_name}

    def get_application_count(self, obj):
        return obj.applications.count()

    def validate(self, attrs):
        if attrs.get('salary_min') and attrs.get('salary_max'):
            if attrs['salary_min'] > attrs['salary_max']:
                raise serializers.ValidationError('salary_min cannot be greater than salary_max.')
        return attrs


class SavedJobSerializer(serializers.ModelSerializer):
    job_detail = JobListSerializer(source='job', read_only=True)

    class Meta:
        model  = SavedJob
        fields = ['id', 'job', 'job_detail', 'saved_at']
        read_only_fields = ['saved_at']
