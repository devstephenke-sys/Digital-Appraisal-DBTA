from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DepartmentViewSet, JobRoleViewSet, UserProfileViewSet, SupervisorAssignmentViewSet

router = DefaultRouter()
router.register(r'departments', DepartmentViewSet)
router.register(r'job-roles', JobRoleViewSet)
router.register(r'profiles', UserProfileViewSet, basename='userprofile')
router.register(r'supervisor-assignments', SupervisorAssignmentViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
