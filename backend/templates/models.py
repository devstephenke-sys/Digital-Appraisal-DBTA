from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from users.models import JobRole, User
import json


class AppraisalTemplate(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    job_role = models.ForeignKey(JobRole, on_delete=models.SET_NULL, null=True, blank=True, related_name='templates')
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_templates')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['job_role']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return self.name


class TemplateVersion(models.Model):
    template = models.ForeignKey(AppraisalTemplate, on_delete=models.CASCADE, related_name='versions')
    version_number = models.CharField(max_length=20)
    effective_date = models.DateField()
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_template_versions')
    approval_date = models.DateTimeField(null=True, blank=True)
    change_description = models.TextField(blank=True)
    configuration_snapshot = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['template', 'version_number']
        ordering = ['-effective_date', '-version_number']
        indexes = [
            models.Index(fields=['template']),
            models.Index(fields=['effective_date']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.template.name} v{self.version_number}"


class Section(models.Model):
    SECTION_CODE_CHOICES = [
        ('A', 'Section A - Key Performance Areas'),
        ('B', 'Section B - Professional Competencies'),
        ('C', 'Section C - DBTA Values & Work Ethics'),
        ('D', 'Section D - Supervisor Performance Appraisal'),
    ]

    template_version = models.ForeignKey(TemplateVersion, on_delete=models.CASCADE, related_name='sections')
    section_code = models.CharField(max_length=10, choices=SECTION_CODE_CHOICES)
    section_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=4, validators=[MinValueValidator(0), MaxValueValidator(1)])
    rating_min = models.DecimalField(max_digits=5, decimal_places=2)
    rating_max = models.DecimalField(max_digits=5, decimal_places=2)
    order_index = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['template_version', 'section_code']
        ordering = ['order_index']
        indexes = [
            models.Index(fields=['template_version']),
            models.Index(fields=['section_code']),
        ]

    def __str__(self):
        return f"{self.section_code}: {self.section_name}"


class PerformanceIndicator(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='indicators')
    parent_indicator = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_indicators')
    indicator_text = models.TextField()
    weight = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True, validators=[MinValueValidator(0)])
    order_index = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order_index']
        indexes = [
            models.Index(fields=['section']),
            models.Index(fields=['parent_indicator']),
        ]

    def __str__(self):
        return self.indicator_text[:100]


class ScoringRule(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='scoring_rules')
    rule_name = models.CharField(max_length=100)
    formula = models.TextField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['rule_name']
        indexes = [
            models.Index(fields=['section']),
        ]

    def __str__(self):
        return f"{self.section.section_code} - {self.rule_name}"


class RatingBand(models.Model):
    template_version = models.ForeignKey(TemplateVersion, on_delete=models.CASCADE, related_name='rating_bands')
    min_score = models.DecimalField(max_digits=5, decimal_places=2)
    max_score = models.DecimalField(max_digits=5, decimal_places=2)
    classification = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    order_index = models.IntegerField()

    class Meta:
        ordering = ['order_index']
        indexes = [
            models.Index(fields=['template_version']),
        ]

    def __str__(self):
        return f"{self.min_score}-{self.max_score}: {self.classification}"
