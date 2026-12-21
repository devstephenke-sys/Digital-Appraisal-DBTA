from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db import transaction
from django.utils import timezone
from django.contrib.auth.models import User
from .models import (
    AppraisalCycle, Appraisal, EmployeeRating, SupervisorRating,
    SectionResult, FinalScore, Comment, SupervisorEvaluation, SupervisorEvaluationRating, DevelopmentPlan
)
from .serializers import (
    AppraisalCycleSerializer, AppraisalSerializer, AppraisalListSerializer,
    EmployeeRatingSerializer, SupervisorRatingSerializer, CommentSerializer,
    SupervisorEvaluationSerializer, SupervisorEvaluationRatingSerializer,
    DashboardStatsSerializer, SupervisorWorkloadSerializer, DevelopmentPlanSerializer
)
from .services import ScoringEngine
from .services.development_plan import DevelopmentPlanGenerator
from templates.models import TemplateVersion, Section, PerformanceIndicator
from users.permissions import IsDirector, IsOwnerOrSupervisorOrDirector, IsOwner, IsSupervisorOfEmployee
from audit.services import AuditService


class AppraisalCycleViewSet(viewsets.ModelViewSet):
    queryset = AppraisalCycle.objects.all()
    serializer_class = AppraisalCycleSerializer
    permission_classes = [permissions.IsAuthenticated, IsDirector]


class AppraisalViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = Appraisal.objects.select_related(
            'employee', 'supervisor', 'cycle', 'template_version', 'template_version__template'
        ).prefetch_related('employee_ratings', 'supervisor_ratings', 'section_results', 'comments')
        
        # Directors can see all appraisals
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Supervisors can see appraisals of their assigned employees
        if hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'SUPERVISOR':
            return queryset.filter(supervisor=user)
        
        # Employees can only see their own appraisals
        return queryset.filter(employee=user)
    
    def get_serializer_class(self):
        if self.action in ['list']:
            return AppraisalListSerializer
        return AppraisalSerializer
    
    def perform_create(self, serializer):
        serializer.save()
    
    @action(detail=False, methods=['get'])
    def my_appraisals(self, request):
        """Get the current user's appraisals"""
        appraisals = self.get_queryset().filter(employee=request.user)
        serializer = AppraisalListSerializer(appraisals, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def submit_self_assessment(self, request, pk=None):
        """Submit employee self-assessment"""
        appraisal = self.get_object()
        
        # Check if user is the employee
        if appraisal.employee != request.user:
            return Response({'detail': 'You can only submit your own assessment'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if status allows submission
        if appraisal.status not in ['NOT_STARTED', 'DRAFT', 'RETURNED']:
            return Response({'detail': f'Cannot submit appraisal in status: {appraisal.status}'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate that all required ratings are present
        template_version = appraisal.template_version
        sections = Section.objects.filter(template_version=template_version)
        indicators = PerformanceIndicator.objects.filter(section__in=sections)
        
        missing_ratings = []
        for indicator in indicators:
            try:
                EmployeeRating.objects.get(appraisal=appraisal, indicator=indicator)
            except EmployeeRating.DoesNotExist:
                missing_ratings.append(indicator.indicator_text)
        
        if missing_ratings:
            return Response({
                'detail': 'Missing required ratings',
                'missing_ratings': missing_ratings
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status
        appraisal.status = 'SELF_SUBMITTED'
        appraisal.self_submitted_at = timezone.now()
        appraisal.status_history = appraisal.status_history + [
            {
                'status': 'SELF_SUBMITTED',
                'timestamp': timezone.now().isoformat(),
                'actor': request.user.get_full_name()
            }
        ]
        appraisal.save()
        
        # Log audit event
        AuditService.log_event(
            actor=request.user,
            action='SELF_ASSESSMENT_SUBMITTED',
            entity_type='Appraisal',
            entity_id=appraisal.id,
            previous_value={'status': 'DRAFT'},
            new_value={'status': 'SELF_SUBMITTED'}
        )
        
        return Response({'detail': 'Self-assessment submitted successfully'})
    
    @action(detail=True, methods=['post'])
    def submit_supervisor_assessment(self, request, pk=None):
        """Submit supervisor assessment and calculate final score"""
        appraisal = self.get_object()
        
        # Check if user is the supervisor or director
        is_supervisor = appraisal.supervisor == request.user
        is_director = request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'DIRECTOR')
        
        if not (is_supervisor or is_director):
            return Response({'detail': 'Only the assigned supervisor or Director can submit the assessment'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if status allows submission
        if appraisal.status != 'SELF_SUBMITTED':
            return Response({'detail': f'Cannot submit supervisor assessment in status: {appraisal.status}'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate that all supervisor ratings are present
        template_version = appraisal.template_version
        sections = Section.objects.filter(template_version=template_version)
        indicators = PerformanceIndicator.objects.filter(section__in=sections)
        
        missing_ratings = []
        for indicator in indicators:
            try:
                SupervisorRating.objects.get(appraisal=appraisal, indicator=indicator)
            except SupervisorRating.DoesNotExist:
                missing_ratings.append(indicator.indicator_text)
        
        if missing_ratings:
            return Response({
                'detail': 'Missing required supervisor ratings',
                'missing_ratings': missing_ratings
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Calculate and save the score
        success, message, final_score = ScoringEngine.save_appraisal_score(appraisal)
        
        if not success:
            return Response({'detail': message}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status
        appraisal.status = 'PENDING_APPROVAL'
        appraisal.supervisor_submitted_at = timezone.now()
        appraisal.status_history = appraisal.status_history + [
            {
                'status': 'PENDING_APPROVAL',
                'timestamp': timezone.now().isoformat(),
                'actor': request.user.get_full_name()
            }
        ]
        appraisal.save()
        
        # Log audit event
        AuditService.log_event(
            actor=request.user,
            action='SUPERVISOR_ASSESSMENT_SUBMITTED',
            entity_type='Appraisal',
            entity_id=appraisal.id,
            previous_value={'status': 'SELF_SUBMITTED'},
            new_value={'status': 'PENDING_APPROVAL', 'final_score': final_score.overall_score}
        )
        
        serializer = self.get_serializer(appraisal)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def return_for_revision(self, request, pk=None):
        """Return appraisal to employee for revision"""
        appraisal = self.get_object()
        reason = request.data.get('reason', '')
        
        if not reason:
            return Response({'detail': 'A reason is required for returning an appraisal'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user is the supervisor or director
        is_supervisor = appraisal.supervisor == request.user
        is_director = request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'DIRECTOR')
        
        if not (is_supervisor or is_director):
            return Response({'detail': 'Only the assigned supervisor or Director can return an appraisal'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if status allows return
        if appraisal.status not in ['SELF_SUBMITTED', 'PENDING_APPROVAL']:
            return Response({'detail': f'Cannot return appraisal in status: {appraisal.status}'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status
        appraisal.status = 'RETURNED'
        appraisal.status_history = appraisal.status_history + [
            {
                'status': 'RETURNED',
                'timestamp': timezone.now().isoformat(),
                'actor': request.user.get_full_name(),
                'reason': reason
            }
        ]
        appraisal.save()
        
        # Log audit event
        AuditService.log_event(
            actor=request.user,
            action='RETURNED_FOR_REVISION',
            entity_type='Appraisal',
            entity_id=appraisal.id,
            previous_value={'status': 'SELF_SUBMITTED'},
            new_value={'status': 'RETURNED'},
            reason=reason
        )
        
        return Response({'detail': 'Appraisal returned for revision'})
    
    @action(detail=True, methods=['post'])
    def finalize(self, request, pk=None):
        """Finalize the appraisal (Director only)"""
        appraisal = self.get_object()
        
        # Only Director can finalize
        if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'DIRECTOR')):
            return Response({'detail': 'Only the Director can finalize appraisals'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if status allows finalization
        if appraisal.status != 'PENDING_APPROVAL':
            return Response({'detail': f'Cannot finalize appraisal in status: {appraisal.status}'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Update status
        appraisal.status = 'FINALIZED'
        appraisal.finalized_at = timezone.now()
        appraisal.status_history = appraisal.status_history + [
            {
                'status': 'FINALIZED',
                'timestamp': timezone.now().isoformat(),
                'actor': request.user.get_full_name()
            }
        ]
        appraisal.save()
        
        # Auto-generate development plan
        DevelopmentPlanGenerator.generate_for_appraisal(appraisal)
        
        # Log audit event
        AuditService.log_event(
            actor=request.user,
            action='FINALIZED',
            entity_type='Appraisal',
            entity_id=appraisal.id,
            previous_value={'status': 'PENDING_APPROVAL'},
            new_value={'status': 'FINALIZED'}
        )
        
        return Response({'detail': 'Appraisal finalized successfully'})
    
    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics (Director only)"""
        # Only Director can access dashboard stats
        if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'DIRECTOR')):
            return Response({'detail': 'Only the Director can access dashboard statistics'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get current active cycle
        active_cycle = AppraisalCycle.objects.filter(is_active=True).first()
        
        if not active_cycle:
            return Response({
                'total_employees': 0,
                'self_assessments_submitted': 0,
                'supervisor_assessments_in_progress': 0,
                'pending_approval': 0,
                'finalized': 0,
                'overdue': 0,
                'returned': 0
            })
        
        queryset = Appraisal.objects.filter(cycle=active_cycle)
        
        stats = {
            'total_employees': queryset.count(),
            'self_assessments_submitted': queryset.filter(status='SELF_SUBMITTED').count(),
            'supervisor_assessments_in_progress': queryset.filter(status='SUPERVISOR_IN_PROGRESS').count(),
            'pending_approval': queryset.filter(status='PENDING_APPROVAL').count(),
            'finalized': queryset.filter(status='FINALIZED').count(),
            'overdue': queryset.filter(
                status__in=['NOT_STARTED', 'DRAFT'],
                cycle__self_assessment_deadline__lt=timezone.now().date()
            ).count(),
            'returned': queryset.filter(status='RETURNED').count()
        }
        
        serializer = DashboardStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def supervisor_workload(self, request):
        """Get supervisor workload statistics (Director only)"""
        # Only Director can access supervisor workload
        if not (request.user.is_superuser or (hasattr(request.user, 'profile') and request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'DIRECTOR')):
            return Response({'detail': 'Only the Director can access supervisor workload'}, status=status.HTTP_403_FORBIDDEN)
        
        active_cycle = AppraisalCycle.objects.filter(is_active=True).first()
        
        if not active_cycle:
            return Response([])
        
        # Get all supervisors with assigned appraisals
        supervisors = User.objects.filter(
            supervised_appraisals__cycle=active_cycle
        ).distinct()
        
        workload_data = []
        for supervisor in supervisors:
            appraisals = Appraisal.objects.filter(
                cycle=active_cycle,
                supervisor=supervisor
            )
            
            workload = {
                'supervisor_id': supervisor.id,
                'supervisor_name': supervisor.get_full_name() or supervisor.username,
                'total_assigned': appraisals.count(),
                'completed': appraisals.filter(status='FINALIZED').count(),
                'in_progress': appraisals.filter(status='SUPERVISOR_IN_PROGRESS').count(),
                'pending': appraisals.filter(status='SELF_SUBMITTED').count(),
                'overdue': appraisals.filter(
                    status__in=['NOT_STARTED', 'DRAFT'],
                    cycle__self_assessment_deadline__lt=timezone.now().date()
                ).count()
            }
            workload_data.append(workload)
        
        serializer = SupervisorWorkloadSerializer(workload_data, many=True)
        return Response(serializer.data)


class EmployeeRatingViewSet(viewsets.ModelViewSet):
    serializer_class = EmployeeRatingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = EmployeeRating.objects.select_related('appraisal', 'indicator', 'indicator__section')
        
        # Directors can see all ratings
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Supervisors can see ratings of their assigned employees
        if hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'SUPERVISOR':
            return queryset.filter(appraisal__supervisor=user)
        
        # Employees can only see their own ratings
        return queryset.filter(appraisal__employee=user)
    
    def perform_create(self, serializer):
        appraisal = serializer.validated_data['appraisal']
        
        # Only the employee can create their own ratings
        if appraisal.employee != self.request.user:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You can only create your own ratings")
        
        # Check if appraisal allows editing
        if appraisal.status not in ['NOT_STARTED', 'DRAFT', 'RETURNED']:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(f"Cannot edit ratings in status: {appraisal.status}")
        
        serializer.save()


class SupervisorRatingViewSet(viewsets.ModelViewSet):
    serializer_class = SupervisorRatingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = SupervisorRating.objects.select_related('appraisal', 'indicator', 'indicator__section')
        
        # Directors can see all ratings
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Supervisors can see ratings of their assigned employees
        if hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'SUPERVISOR':
            return queryset.filter(appraisal__supervisor=user)
        
        # Employees can only see their own supervisor ratings if finalized
        return queryset.filter(appraisal__employee=user, appraisal__status='FINALIZED')
    
    def perform_create(self, serializer):
        appraisal = serializer.validated_data['appraisal']
        
        # Only the supervisor or director can create supervisor ratings
        is_supervisor = appraisal.supervisor == self.request.user
        is_director = self.request.user.is_superuser or (hasattr(self.request.user, 'profile') and self.request.user.profile.job_role and self.request.user.profile.job_role.name.upper() == 'DIRECTOR')
        
        if not (is_supervisor or is_director):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only the assigned supervisor or Director can create supervisor ratings")
        
        # Check if appraisal allows editing
        if appraisal.status != 'SELF_SUBMITTED':
            from rest_framework.exceptions import ValidationError
            raise ValidationError(f"Cannot edit supervisor ratings in status: {appraisal.status}")
        
        serializer.save()


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = Comment.objects.select_related('appraisal', 'author')
        
        # Directors can see all comments
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Supervisors can see comments of their assigned employees
        if hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'SUPERVISOR':
            return queryset.filter(appraisal__supervisor=user)
        
        # Employees can only see their own comments
        return queryset.filter(appraisal__employee=user)
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class SupervisorEvaluationViewSet(viewsets.ModelViewSet):
    serializer_class = SupervisorEvaluationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = SupervisorEvaluation.objects.select_related('evaluator', 'supervisor', 'cycle')
        
        # Directors can see all evaluations
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Users can only see their own evaluations
        return queryset.filter(evaluator=user)
    
    def perform_create(self, serializer):
        serializer.save(evaluator=self.request.user)


class DevelopmentPlanViewSet(viewsets.ModelViewSet):
    serializer_class = DevelopmentPlanSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = DevelopmentPlan.objects.select_related('appraisal__employee', 'appraisal__cycle')
        
        # Directors can see all development plans
        if user.is_superuser or (hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'DIRECTOR'):
            return queryset
        
        # Supervisors can see development plans of their assigned employees
        if hasattr(user, 'profile') and user.profile.job_role and user.profile.job_role.name.upper() == 'SUPERVISOR':
            return queryset.filter(appraisal__supervisor=user)
        
        # Employees can only see their own development plans
        return queryset.filter(appraisal__employee=user)
    
    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        """Auto-generate development plan from appraisal results"""
        development_plan = self.get_object()
        appraisal = development_plan.appraisal
        
        # Generate the plan
        generated_plan = DevelopmentPlanGenerator.generate_for_appraisal(appraisal)
        
        if generated_plan:
            serializer = self.get_serializer(generated_plan)
            return Response(serializer.data)
        else:
            return Response(
                {'detail': 'Cannot generate development plan - appraisal not finalized'},
                status=status.HTTP_400_BAD_REQUEST
            )
