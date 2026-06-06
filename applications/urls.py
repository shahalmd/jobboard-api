from django.urls import path
from .views import (
    ApplyView, MyApplicationsView, MyApplicationDetailView,
    JobApplicationsView, ApplicationStatusView, InterviewView,
)

urlpatterns = [
    # Job Seeker
    path('apply/',            ApplyView.as_view(),              name='apply'),
    path('mine/',             MyApplicationsView.as_view(),     name='my-applications'),
    path('mine/<int:pk>/',    MyApplicationDetailView.as_view(),name='my-application-detail'),

    # Employer
    path('job/<int:job_id>/', JobApplicationsView.as_view(),    name='job-applications'),
    path('<int:pk>/status/',  ApplicationStatusView.as_view(),  name='application-status'),
    path('<int:app_id>/interview/', InterviewView.as_view(),    name='interview'),
]
