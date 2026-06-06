"""
accounts/views.py
"""
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, EmployerProfile, JobSeekerProfile
from .serializers import (
    CustomTokenObtainPairSerializer, RegisterSerializer,
    UserSerializer, EmployerProfileSerializer,
    JobSeekerProfileSerializer, ChangePasswordSerializer,
)


# ─── Auth ─────────────────────────────────────────────────────────────────────
class CustomTokenObtainPairView(TokenObtainPairView):
    """Login — returns JWT access + refresh tokens with user info."""
    serializer_class = CustomTokenObtainPairSerializer


class LogoutView(APIView):
    """Blacklist the refresh token on logout."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data['refresh']
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'detail': 'Logged out successfully.'}, status=status.HTTP_205_RESET_CONTENT)
        except Exception:
            return Response({'detail': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)


# ─── Registration ─────────────────────────────────────────────────────────────
class RegisterView(generics.CreateAPIView):
    """Register a new user (job_seeker or employer)."""
    queryset            = User.objects.all()
    serializer_class    = RegisterSerializer
    permission_classes  = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        # Return tokens on registration
        tokens = RefreshToken.for_user(user)
        return Response({
            'user':    UserSerializer(user).data,
            'access':  str(tokens.access_token),
            'refresh': str(tokens),
        }, status=status.HTTP_201_CREATED)


# ─── Profile ──────────────────────────────────────────────────────────────────
class MeView(generics.RetrieveUpdateAPIView):
    """Get or update the current user's own profile."""
    serializer_class   = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class EmployerProfileView(generics.RetrieveUpdateAPIView):
    """Employer can view/update their company profile."""
    serializer_class   = EmployerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, _ = EmployerProfile.objects.get_or_create(
            user=self.request.user,
            defaults={'company_name': self.request.user.full_name}
        )
        return profile


class JobSeekerProfileView(generics.RetrieveUpdateAPIView):
    """Job seeker can view/update their seeker profile."""
    serializer_class   = JobSeekerProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, _ = JobSeekerProfile.objects.get_or_create(user=self.request.user)
        return profile


# ─── Change Password ──────────────────────────────────────────────────────────
class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({'detail': 'Password updated successfully.'})
