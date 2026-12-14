from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet, JobRoleViewSet, UserProfileViewSet, 
    SupervisorAssignmentViewSet, LoginView, LogoutView
)

router = DefaultRouter()
router.register(r'departments', DepartmentViewSet)
router.register(r'job-roles', JobRoleViewSet)
router.register(r'profiles', UserProfileViewSet, basename='userprofile')
router.register(r'supervisor-assignments', SupervisorAssignmentViewSet)

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('', include(router.urls)),
]
