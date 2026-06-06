"""
jobs/views.py
"""
from rest_framework import generics, permissions, status, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import Job, Category, SavedJob
from .serializers import (
    JobListSerializer, JobDetailSerializer,
    CategorySerializer, SavedJobSerializer,
)
from .permissions import IsEmployerOrReadOnly, IsJobOwnerOrReadOnly, IsAdminOrReadOnly
from .filters import JobFilter


# ─── Categories ───────────────────────────────────────────────────────────────
class CategoryListCreateView(generics.ListCreateAPIView):
    queryset           = Category.objects.all()
    serializer_class   = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]


# ─── Jobs ─────────────────────────────────────────────────────────────────────
class JobListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/jobs/          — List all active jobs (filterable, searchable)
    POST /api/jobs/          — Employer creates a new job
    """
    permission_classes = [IsEmployerOrReadOnly]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class    = JobFilter
    search_fields      = ['title', 'description', 'skills_required', 'location']
    ordering_fields    = ['posted_at', 'salary_min', 'views']
    ordering           = ['-posted_at']

    def get_queryset(self):
        user = self.request.user
        # Employer sees their own jobs (all statuses); others see active only
        if user.is_authenticated and user.role == 'employer':
            return Job.objects.filter(employer=user)
        return Job.objects.filter(status='active')

    def get_serializer_class(self):
        return JobListSerializer

    def perform_create(self, serializer):
        serializer.save(employer=self.request.user)


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/jobs/<id>/  — Job detail (increments view count)
    PUT    /api/jobs/<id>/  — Employer updates their job
    DELETE /api/jobs/<id>/  — Employer deletes their job
    """
    queryset           = Job.objects.all()
    serializer_class   = JobDetailSerializer
    permission_classes = [IsEmployerOrReadOnly, IsJobOwnerOrReadOnly]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Increment views
        Job.objects.filter(pk=instance.pk).update(views=instance.views + 1)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


# ─── My Jobs (Employer) ───────────────────────────────────────────────────────
class MyJobsView(generics.ListAPIView):
    """Employer can see all their posted jobs."""
    serializer_class   = JobListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Job.objects.filter(employer=self.request.user)


# ─── Saved Jobs (Job Seeker) ──────────────────────────────────────────────────
class SavedJobView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """List all saved jobs for the current user."""
        saved = SavedJob.objects.filter(user=request.user).select_related('job')
        serializer = SavedJobSerializer(saved, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Save a job."""
        job_id = request.data.get('job')
        try:
            job = Job.objects.get(pk=job_id)
        except Job.DoesNotExist:
            return Response({'detail': 'Job not found.'}, status=status.HTTP_404_NOT_FOUND)

        obj, created = SavedJob.objects.get_or_create(user=request.user, job=job)
        if not created:
            return Response({'detail': 'Job already saved.'}, status=status.HTTP_200_OK)
        return Response(SavedJobSerializer(obj).data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        """Unsave a job."""
        job_id = request.data.get('job')
        SavedJob.objects.filter(user=request.user, job_id=job_id).delete()
        return Response({'detail': 'Job removed from saved list.'}, status=status.HTTP_204_NO_CONTENT)


# ─── Stats ────────────────────────────────────────────────────────────────────
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def job_stats(request):
    """Public stats endpoint."""
    return Response({
        'total_jobs':       Job.objects.filter(status='active').count(),
        'total_categories': Category.objects.count(),
        'remote_jobs':      Job.objects.filter(status='active', is_remote=True).count(),
        'internships':      Job.objects.filter(status='active', job_type='internship').count(),
        'fresher_jobs':     Job.objects.filter(status='active', experience='fresher').count(),
    })
