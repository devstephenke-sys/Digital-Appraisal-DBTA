from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    AppraisalCycle, Appraisal, EmployeeRating, SupervisorRating,
    SectionResult, FinalScore, Comment, SupervisorEvaluation, SupervisorEvaluationRating, DevelopmentPlan
)
from templates.models import TemplateVersion, Section, PerformanceIndicator
from users.serializers import UserSerializer


class AppraisalCycleSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppraisalCycle
        fields = [
            'id', 'name', 'description', 'start_date', 'end_date',
            'self_assessment_deadline', 'supervisor_assessment_deadline',
            'approval_deadline', 'is_active', 'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']


class PerformanceIndicatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerformanceIndicator
        fields = ['id', 'indicator_text', 'weight', 'order_index']


class SectionSerializer(serializers.ModelSerializer):
    indicators = PerformanceIndicatorSerializer(many=True, read_only=True)
    
    class Meta:
        model = Section
        fields = ['id', 'section_code', 'section_name', 'description', 'weight', 'rating_min', 'rating_max', 'order_index', 'indicators']


class TemplateVersionSerializer(serializers.ModelSerializer):
    sections = SectionSerializer(many=True, read_only=True)
    
    class Meta:
        model = TemplateVersion
        fields = ['id', 'template', 'version_number', 'effective_date', 'approved_by', 'approval_date', 'change_description', 'is_active', 'sections']


class EmployeeRatingSerializer(serializers.ModelSerializer):
    indicator_text = serializers.CharField(source='indicator.indicator_text', read_only=True)
    section_code = serializers.CharField(source='indicator.section.section_code', read_only=True)
    
    class Meta:
        model = EmployeeRating
        fields = ['id', 'indicator', 'indicator_text', 'section_code', 'rating', 'comment', 'evidence_file_paths', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class SupervisorRatingSerializer(serializers.ModelSerializer):
    indicator_text = serializers.CharField(source='indicator.indicator_text', read_only=True)
    section_code = serializers.CharField(source='indicator.section.section_code', read_only=True)
    
    class Meta:
        model = SupervisorRating
        fields = ['id', 'indicator', 'indicator_text', 'section_code', 'rating', 'comment', 'observations', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class SectionResultSerializer(serializers.ModelSerializer):
    section_code = serializers.CharField(source='section.section_code', read_only=True)
    section_name = serializers.CharField(source='section.section_name', read_only=True)
    
    class Meta:
        model = SectionResult
        fields = ['id', 'section', 'section_code', 'section_name', 'raw_score', 'weighted_score', 'max_score', 'calculated_at']


class FinalScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinalScore
        fields = ['id', 'overall_score', 'classification', 'template_version', 'calculation_snapshot', 'calculated_at']
        read_only_fields = ['calculated_at']


class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'author', 'author_name', 'comment_text', 'is_private', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class AppraisalSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    cycle_name = serializers.CharField(source='cycle.name', read_only=True)
    template_name = serializers.CharField(source='template_version.template.name', read_only=True)
    employee_ratings = EmployeeRatingSerializer(many=True, read_only=True)
    supervisor_ratings = SupervisorRatingSerializer(many=True, read_only=True)
    section_results = SectionResultSerializer(many=True, read_only=True)
    final_score = FinalScoreSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Appraisal
        fields = [
            'id', 'employee', 'employee_name', 'supervisor', 'supervisor_name',
            'cycle', 'cycle_name', 'template_version', 'template_name',
            'status', 'status_history', 'self_submitted_at', 'supervisor_submitted_at',
            'approved_at', 'finalized_at', 'reopened_at', 'created_at', 'updated_at',
            'employee_ratings', 'supervisor_ratings', 'section_results', 'final_score', 'comments'
        ]
        read_only_fields = ['created_at', 'updated_at', 'self_submitted_at', 'supervisor_submitted_at', 'approved_at', 'finalized_at', 'reopened_at']


class AppraisalListSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.get_full_name', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    cycle_name = serializers.CharField(source='cycle.name', read_only=True)
    template_name = serializers.CharField(source='template_version.template.name', read_only=True)
    
    class Meta:
        model = Appraisal
        fields = [
            'id', 'employee', 'employee_name', 'supervisor', 'supervisor_name',
            'cycle', 'cycle_name', 'template_version', 'template_name',
            'status', 'self_submitted_at', 'supervisor_submitted_at', 'finalized_at'
        ]


class SupervisorEvaluationRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupervisorEvaluationRating
        fields = ['id', 'assessment_area', 'weight', 'rating', 'weighted_score', 'comment', 'created_at']
        read_only_fields = ['created_at']


class SupervisorEvaluationSerializer(serializers.ModelSerializer):
    evaluator_name = serializers.CharField(source='evaluator.get_full_name', read_only=True)
    supervisor_name = serializers.CharField(source='supervisor.get_full_name', read_only=True)
    cycle_name = serializers.CharField(source='cycle.name', read_only=True)
    ratings = SupervisorEvaluationRatingSerializer(many=True, read_only=True)
    
    class Meta:
        model = SupervisorEvaluation
        fields = [
            'id', 'evaluator', 'evaluator_name', 'supervisor', 'supervisor_name',
            'cycle', 'cycle_name', 'status', 'submitted_at', 'is_anonymous',
            'created_at', 'updated_at', 'ratings'
        ]
        read_only_fields = ['created_at', 'updated_at', 'submitted_at']


class DevelopmentPlanSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='appraisal.employee.get_full_name', read_only=True)
    cycle_name = serializers.CharField(source='appraisal.cycle.name', read_only=True)
    
    class Meta:
        model = DevelopmentPlan
        fields = [
            'id', 'appraisal', 'employee_name', 'cycle_name',
            'strengths', 'areas_for_improvement', 'development_goals',
            'recommended_training', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class DashboardStatsSerializer(serializers.Serializer):
    total_employees = serializers.IntegerField()
    self_assessments_submitted = serializers.IntegerField()
    supervisor_assessments_in_progress = serializers.IntegerField()
    pending_approval = serializers.IntegerField()
    finalized = serializers.IntegerField()
    overdue = serializers.IntegerField()
    returned = serializers.IntegerField()


class SupervisorWorkloadSerializer(serializers.Serializer):
    supervisor_id = serializers.IntegerField()
    supervisor_name = serializers.CharField()
    total_assigned = serializers.IntegerField()
    completed = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    pending = serializers.IntegerField()
    overdue = serializers.IntegerField()
