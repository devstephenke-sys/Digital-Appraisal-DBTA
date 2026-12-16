from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import Department, JobRole, UserProfile, SupervisorAssignment
from .serializers import (
    DepartmentSerializer, JobRoleSerializer, UserSerializer,
    UserProfileSerializer, UserProfileDetailSerializer, SupervisorAssignmentSerializer
)
from .permissions import IsDirector, IsOwnerOrSupervisorOrDirector


@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    """Custom login view that handles session authentication"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response(
                {'detail': 'Username and password are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return Response({
                'detail': 'Login successful',
                'user': UserSerializer(user).data
            })
        else:
            return Response(
                {'detail': 'Invalid credentials'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )


@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(APIView):
    """Custom logout view"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        logout(request)
        return Response({'detail': 'Logout successful'})


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsDirector]


class JobRoleViewSet(viewsets.ModelViewSet):
    queryset = JobRole.objects.all()
    serializer_class = JobRoleSerializer
    permission_classes = [permissions.IsAuthenticated, IsDirector]


class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.select_related('user', 'department', 'job_role', 'supervisor').all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action in ['retrieve', 'update', 'partial_update']:
            return UserProfileDetailSerializer
        return UserProfileSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        # Directors can see all profiles
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Supervisors can see their assigned employees
        if hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'SUPERVISOR':
            return queryset.filter(supervisor=user)
        
        # Employees can only see their own profile
        return queryset.filter(user=user)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get the current user's profile"""
        try:
            profile = request.user.profile
            serializer = UserProfileDetailSerializer(profile)
            return Response(serializer.data)
        except UserProfile.DoesNotExist:
            return Response({'detail': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


class SupervisorAssignmentViewSet(viewsets.ModelViewSet):
    queryset = SupervisorAssignment.objects.select_related('supervisor', 'employee').all()
    serializer_class = SupervisorAssignmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsDirector]
