from django.urls import path
from .views import (
    CategoryListCreateView,
    JobListCreateView, JobDetailView,
    MyJobsView, SavedJobView, job_stats,
)

urlpatterns = [
    path('',            JobListCreateView.as_view(), name='job-list'),
    path('<int:pk>/',   JobDetailView.as_view(),     name='job-detail'),
    path('my/',         MyJobsView.as_view(),         name='my-jobs'),
    path('saved/',      SavedJobView.as_view(),        name='saved-jobs'),
    path('stats/',      job_stats,                    name='job-stats'),
    path('categories/', CategoryListCreateView.as_view(), name='categories'),
]
