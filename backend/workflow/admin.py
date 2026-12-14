from django.contrib import admin
from .models import ApprovalRecord, Notification, SystemConfig


@admin.register(ApprovalRecord)
class ApprovalRecordAdmin(admin.ModelAdmin):
    list_display = ['appraisal', 'approver', 'action', 'created_at']
    list_filter = ['action']
    raw_id_fields = ['appraisal', 'approver']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'title', 'is_read', 'created_at']
    list_filter = ['type', 'is_read']
    search_fields = ['title', 'message']
    raw_id_fields = ['user', 'appraisal']


@admin.register(SystemConfig)
class SystemConfigAdmin(admin.ModelAdmin):
    list_display = ['key', 'updated_at', 'updated_by']
    list_filter = ['key']
    raw_id_fields = ['updated_by']
