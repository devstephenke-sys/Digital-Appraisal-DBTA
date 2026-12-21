from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
from templates.models import TemplateVersion, Section, PerformanceIndicator
import json


class AppraisalCycle(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    self_assessment_deadline = models.DateField(null=True, blank=True)
    supervisor_assessment_deadline = models.DateField(null=True, blank=True)
    approval_deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_cycles')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['start_date', 'end_date']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name


class Appraisal(models.Model):
    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('DRAFT', 'Draft'),
        ('SELF_SUBMITTED', 'Self-Assessment Submitted'),
        ('SUPERVISOR_IN_PROGRESS', 'Supervisor Assessment In Progress'),
        ('RETURNED', 'Returned for Revision'),
        ('PENDING_APPROVAL', 'Pending Director Approval'),
        ('FINALIZED', 'Finalized'),
        ('REOPENED', 'Reopened'),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appraisals')
    supervisor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='supervised_appraisals')
    cycle = models.ForeignKey(AppraisalCycle, on_delete=models.SET_NULL, null=True, related_name='appraisals')
    template_version = models.ForeignKey(TemplateVersion, on_delete=models.SET_NULL, null=True, related_name='appraisals')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='NOT_STARTED')
    status_history = models.JSONField(default=list)
    self_submitted_at = models.DateTimeField(null=True, blank=True)
    supervisor_submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    finalized_at = models.DateTimeField(null=True, blank=True)
    reopened_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['employee']),
            models.Index(fields=['supervisor']),
            models.Index(fields=['cycle']),
            models.Index(fields=['template_version']),
            models.Index(fields=['status']),
            models.Index(fields=['self_submitted_at', 'supervisor_submitted_at', 'finalized_at']),
        ]

    def __str__(self):
        return f"{self.employee.get_full_name()} - {self.cycle.name if self.cycle else 'No Cycle'}"


class EmployeeRating(models.Model):
    appraisal = models.ForeignKey(Appraisal, on_delete=models.CASCADE, related_name='employee_ratings')
    indicator = models.ForeignKey(PerformanceIndicator, on_delete=models.CASCADE, related_name='employee_ratings')
    rating = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    comment = models.TextField(blank=True)
    evidence_file_paths = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['appraisal', 'indicator']
        indexes = [
            models.Index(fields=['appraisal']),
            models.Index(fields=['indicator']),
        ]

    def __str__(self):
        return f"{self.appraisal.employee.get_full_name()} - {self.indicator.indicator_text[:50]}"


class SupervisorRating(models.Model):
    appraisal = models.ForeignKey(Appraisal, on_delete=models.CASCADE, related_name='supervisor_ratings')
    indicator = models.ForeignKey(PerformanceIndicator, on_delete=models.CASCADE, related_name='supervisor_ratings')
    rating = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    comment = models.TextField(blank=True)
    observations = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['appraisal', 'indicator']
        indexes = [
            models.Index(fields=['appraisal']),
            models.Index(fields=['indicator']),
        ]

    def __str__(self):
        return f"Supervisor - {self.appraisal.employee.get_full_name()} - {self.indicator.indicator_text[:50]}"


class SectionResult(models.Model):
    appraisal = models.ForeignKey(Appraisal, on_delete=models.CASCADE, related_name='section_results')
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='section_results')
    raw_score = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    weighted_score = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    max_score = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    calculated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['appraisal', 'section']
        indexes = [
            models.Index(fields=['appraisal']),
            models.Index(fields=['section']),
        ]

    def __str__(self):
        return f"{self.appraisal.employee.get_full_name()} - {self.section.section_code}"


class FinalScore(models.Model):
    appraisal = models.OneToOneField(Appraisal, on_delete=models.CASCADE, related_name='final_score')
    overall_score = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    classification = models.CharField(max_length=50, null=True, blank=True)
    template_version = models.ForeignKey(TemplateVersion, on_delete=models.SET_NULL, null=True, related_name='final_scores')
    calculation_snapshot = models.JSONField(default=dict)
    calculated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['appraisal']),
            models.Index(fields=['template_version']),
        ]

    def __str__(self):
        return f"{self.appraisal.employee.get_full_name()} - {self.overall_score}"


class Comment(models.Model):
    appraisal = models.ForeignKey(Appraisal, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    comment_text = models.TextField()
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['appraisal']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return f"{self.author.get_full_name() if self.author else 'Unknown'} - {self.comment_text[:50]}"


# Section D: Supervisor Performance Appraisal (Employee Feedback)
class SupervisorEvaluation(models.Model):
    STATUS_CHOICES = [
        ('NOT_STARTED', 'Not Started'),
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
    ]

    evaluator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='supervisor_evaluations_given')
    supervisor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='supervisor_evaluations_received')
    cycle = models.ForeignKey(AppraisalCycle, on_delete=models.SET_NULL, null=True, related_name='supervisor_evaluations')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='NOT_STARTED')
    submitted_at = models.DateTimeField(null=True, blank=True)
    is_anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['evaluator', 'supervisor', 'cycle']
        indexes = [
            models.Index(fields=['evaluator']),
            models.Index(fields=['supervisor']),
            models.Index(fields=['cycle']),
        ]

    def __str__(self):
        return f"Evaluation of {self.supervisor.get_full_name()} by {self.evaluator.get_full_name()}"


class SupervisorEvaluationRating(models.Model):
    ASSESSMENT_AREA_CHOICES = [
        ('LEADERSHIP_DIRECTION', 'Leadership & Direction (20%)'),
        ('COMMUNICATION', 'Communication (20%)'),
        ('COACHING_DEVELOPMENT', 'Coaching & Development (20%)'),
        ('PERFORMANCE_MANAGEMENT', 'Performance Management (15%)'),
        ('CULTURE_TEAMWORK', 'Culture & Teamwork (15%)'),
        ('STRATEGIC_LEADERSHIP', 'Strategic Leadership (10%)'),
    ]

    evaluation = models.ForeignKey(SupervisorEvaluation, on_delete=models.CASCADE, related_name='ratings')
    assessment_area = models.CharField(max_length=100, choices=ASSESSMENT_AREA_CHOICES)
    weight = models.DecimalField(max_digits=5, decimal_places=4, validators=[MinValueValidator(0)])
    rating = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(5)])
    weighted_score = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['evaluation', 'assessment_area']
        indexes = [
            models.Index(fields=['evaluation']),
        ]

    def __str__(self):
        return f"{self.evaluation.supervisor.get_full_name()} - {self.assessment_area}"


# Development Plan: Auto-generated from appraisal results
class DevelopmentPlan(models.Model):
    appraisal = models.OneToOneField(Appraisal, on_delete=models.CASCADE, related_name='development_plan')
    strengths = models.TextField(blank=True)
    areas_for_improvement = models.TextField(blank=True)
    development_goals = models.JSONField(default=list)  # List of goals with deadlines
    recommended_training = models.JSONField(default=list)  # List of training resources
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['appraisal']),
        ]

    def __str__(self):
        return f"Development Plan for {self.appraisal.employee.get_full_name()}"
