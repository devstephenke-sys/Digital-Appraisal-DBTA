from django.contrib import admin
from .models import (
    AppraisalCycle, Appraisal, EmployeeRating, SupervisorRating,
    SectionResult, FinalScore, Comment, SupervisorEvaluation, SupervisorEvaluationRating
)


@admin.register(AppraisalCycle)
class AppraisalCycleAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_date', 'end_date', 'self_assessment_deadline', 'supervisor_assessment_deadline', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']


@admin.register(Appraisal)
class AppraisalAdmin(admin.ModelAdmin):
    list_display = ['employee', 'supervisor', 'cycle', 'status', 'self_submitted_at', 'finalized_at']
    list_filter = ['status', 'cycle']
    search_fields = ['employee__first_name', 'employee__last_name']
    raw_id_fields = ['employee', 'supervisor', 'cycle', 'template_version']


@admin.register(EmployeeRating)
class EmployeeRatingAdmin(admin.ModelAdmin):
    list_display = ['appraisal', 'indicator', 'rating', 'created_at']
    list_filter = ['rating']
    raw_id_fields = ['appraisal', 'indicator']


@admin.register(SupervisorRating)
class SupervisorRatingAdmin(admin.ModelAdmin):
    list_display = ['appraisal', 'indicator', 'rating', 'created_at']
    list_filter = ['rating']
    raw_id_fields = ['appraisal', 'indicator']


@admin.register(SectionResult)
class SectionResultAdmin(admin.ModelAdmin):
    list_display = ['appraisal', 'section', 'weighted_score', 'calculated_at']
    raw_id_fields = ['appraisal', 'section']


@admin.register(FinalScore)
class FinalScoreAdmin(admin.ModelAdmin):
    list_display = ['appraisal', 'overall_score', 'classification', 'calculated_at']
    list_filter = ['classification']
    raw_id_fields = ['appraisal', 'template_version']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['appraisal', 'author', 'is_private', 'created_at']
    list_filter = ['is_private']
    raw_id_fields = ['appraisal', 'author']


@admin.register(SupervisorEvaluation)
class SupervisorEvaluationAdmin(admin.ModelAdmin):
    list_display = ['evaluator', 'supervisor', 'cycle', 'status', 'submitted_at', 'is_anonymous']
    list_filter = ['status', 'is_anonymous']
    raw_id_fields = ['evaluator', 'supervisor', 'cycle']


@admin.register(SupervisorEvaluationRating)
class SupervisorEvaluationRatingAdmin(admin.ModelAdmin):
    list_display = ['evaluation', 'assessment_area', 'rating', 'weighted_score']
    list_filter = ['assessment_area']
    raw_id_fields = ['evaluation']
