from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AppraisalCycleViewSet, AppraisalViewSet, EmployeeRatingViewSet,
    SupervisorRatingViewSet, CommentViewSet, SupervisorEvaluationViewSet, DevelopmentPlanViewSet
)

router = DefaultRouter()
router.register(r'cycles', AppraisalCycleViewSet)
router.register(r'', AppraisalViewSet, basename='appraisal')
router.register(r'employee-ratings', EmployeeRatingViewSet, basename='employeerating')
router.register(r'supervisor-ratings', SupervisorRatingViewSet, basename='supervisorrating')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'supervisor-evaluations', SupervisorEvaluationViewSet, basename='supervisorevaluation')
router.register(r'development-plans', DevelopmentPlanViewSet, basename='developmentplan')

urlpatterns = [
    path('', include(router.urls)),
]
