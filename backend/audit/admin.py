from django.contrib import admin
from .models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ['actor', 'action', 'entity_type', 'entity_id', 'created_at']
    list_filter = ['action', 'entity_type']
    search_fields = ['actor__first_name', 'actor__last_name', 'entity_type']
    raw_id_fields = ['actor']
    readonly_fields = ['actor', 'action', 'entity_type', 'entity_id', 'previous_value', 'new_value', 'reason', 'request_id', 'ip_address', 'user_agent', 'created_at']
