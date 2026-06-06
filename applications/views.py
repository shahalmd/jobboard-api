"""
applications/views.py
"""
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Application, Interview
from .serializers import (
    ApplicationCreateSerializer, ApplicationListSerializer,
    ApplicationDetailSerializer, ApplicationStatusUpdateSerializer,
    InterviewSerializer,
)
from jobs.models import Job


class IsJobSeeker(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'job_seeker'


class IsEmployer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'employer'


# ─── Job Seeker: Apply & My Applications ─────────────────────────────────────
class ApplyView(generics.CreateAPIView):
    """
    POST /api/applications/apply/
    Job seeker applies to a job.
    """
    serializer_class   = ApplicationCreateSerializer
    permission_classes = [IsJobSeeker]

    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        app = serializer.save(applicant=request.user)
        return Response(
            ApplicationDetailSerializer(app).data,
            status=status.HTTP_201_CREATED
        )


class MyApplicationsView(generics.ListAPIView):
    """
    GET /api/applications/mine/
    Job seeker sees all their applications.
    """
    serializer_class   = ApplicationListSerializer
    permission_classes = [IsJobSeeker]

    def get_queryset(self):
        qs = Application.objects.filter(applicant=self.request.user)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class MyApplicationDetailView(generics.RetrieveDestroyAPIView):
    """
    GET    /api/applications/mine/<id>/  — View application detail
    DELETE /api/applications/mine/<id>/  — Withdraw application
    """
    serializer_class   = ApplicationDetailSerializer
    permission_classes = [IsJobSeeker]

    def get_queryset(self):
        return Application.objects.filter(applicant=self.request.user)

    def destroy(self, request, *args, **kwargs):
        app = self.get_object()
        if app.status not in ('applied', 'reviewing'):
            return Response(
                {'detail': 'Cannot withdraw after shortlisting.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        app.status = 'withdrawn'
        app.save()
        return Response({'detail': 'Application withdrawn.'}, status=status.HTTP_200_OK)


# ─── Employer: Manage Applications ───────────────────────────────────────────
class JobApplicationsView(generics.ListAPIView):
    """
    GET /api/applications/job/<job_id>/
    Employer sees all applicants for their job.
    """
    serializer_class   = ApplicationListSerializer
    permission_classes = [IsEmployer]

    def get_queryset(self):
        job = get_object_or_404(Job, pk=self.kwargs['job_id'], employer=self.request.user)
        qs  = Application.objects.filter(job=job)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class ApplicationStatusView(generics.RetrieveUpdateAPIView):
    """
    GET   /api/applications/<id>/status/  — View full application
    PATCH /api/applications/<id>/status/  — Employer updates status
    """
    permission_classes = [IsEmployer]

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return ApplicationStatusUpdateSerializer
        return ApplicationDetailSerializer

    def get_queryset(self):
        # Only applications belonging to the employer's jobs
        return Application.objects.filter(job__employer=self.request.user)


# ─── Interviews ───────────────────────────────────────────────────────────────
class InterviewView(APIView):
    """Schedule an interview for a shortlisted application."""
    permission_classes = [IsEmployer]

    def post(self, request, app_id):
        application = get_object_or_404(
            Application, pk=app_id, job__employer=request.user
        )
        serializer = InterviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        interview = serializer.save(application=application)
        # Auto-update application status to interview
        application.status = 'interview'
        application.save()
        return Response(InterviewSerializer(interview).data, status=status.HTTP_201_CREATED)

    def get(self, request, app_id):
        application = get_object_or_404(
            Application, pk=app_id, job__employer=request.user
        )
        interviews = application.interviews.all()
        return Response(InterviewSerializer(interviews, many=True).data)
