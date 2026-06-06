from django.urls import path
from .views import (
    RegisterView, MeView,
    EmployerProfileView, JobSeekerProfileView,
    ChangePasswordView,
)

urlpatterns = [
    path('register/',          RegisterView.as_view(),          name='register'),
    path('me/',                MeView.as_view(),                name='me'),
    path('me/employer/',       EmployerProfileView.as_view(),   name='employer-profile'),
    path('me/seeker/',         JobSeekerProfileView.as_view(),  name='seeker-profile'),
    path('me/change-password/',ChangePasswordView.as_view(),    name='change-password'),
]
