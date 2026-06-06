"""
JobBoard API - Main URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.views import CustomTokenObtainPairView, LogoutView

# ─── Admin Customization ──────────────────────────────────────────────────────
admin.site.site_header  = "JobBoard Admin"
admin.site.site_title   = "JobBoard Admin Portal"
admin.site.index_title  = "Welcome to JobBoard Admin"

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Auth
    path('api/auth/login/',   CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/auth/refresh/', TokenRefreshView.as_view(),          name='token_refresh'),
    path('api/auth/logout/',  LogoutView.as_view(),                name='logout'),

    # App routes
    path('api/accounts/',     include('accounts.urls')),
    path('api/jobs/',         include('jobs.urls')),
    path('api/applications/', include('applications.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
