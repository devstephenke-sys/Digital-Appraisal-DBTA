from django.contrib import admin
from .models import AppraisalTemplate, TemplateVersion, Section, PerformanceIndicator, ScoringRule, RatingBand


@admin.register(AppraisalTemplate)
class AppraisalTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'job_role', 'is_active', 'created_at']
    list_filter = ['is_active', 'job_role']
    search_fields = ['name', 'description']


@admin.register(TemplateVersion)
class TemplateVersionAdmin(admin.ModelAdmin):
    list_display = ['template', 'version_number', 'effective_date', 'is_active', 'approved_by']
    list_filter = ['is_active', 'effective_date']
    search_fields = ['template__name', 'version_number']


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['template_version', 'section_code', 'section_name', 'weight', 'order_index']
    list_filter = ['section_code']
    search_fields = ['section_name']


@admin.register(PerformanceIndicator)
class PerformanceIndicatorAdmin(admin.ModelAdmin):
    list_display = ['section', 'indicator_text', 'weight', 'order_index']
    list_filter = ['section']
    search_fields = ['indicator_text']


@admin.register(ScoringRule)
class ScoringRuleAdmin(admin.ModelAdmin):
    list_display = ['section', 'rule_name']
    list_filter = ['section']
    search_fields = ['rule_name']


@admin.register(RatingBand)
class RatingBandAdmin(admin.ModelAdmin):
    list_display = ['template_version', 'min_score', 'max_score', 'classification', 'order_index']
    list_filter = ['template_version', 'classification']
