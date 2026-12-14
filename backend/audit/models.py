from django.db import models
from django.contrib.auth.models import User


class AuditEvent(models.Model):
    ACTION_CHOICES = [
        # Authentication
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('PASSWORD_CHANGE', 'Password Change'),
        ('ACCOUNT_LOCKOUT', 'Account Lockout'),
        # User Management
        ('USER_CREATED', 'User Created'),
        ('USER_UPDATED', 'User Updated'),
        ('USER_DELETED', 'User Deleted'),
        ('ROLE_CHANGED', 'Role Changed'),
        ('SUPERVISOR_ASSIGNMENT_CHANGED', 'Supervisor Assignment Changed'),
        # Appraisal Events
        ('APPRAISAL_CREATED', 'Appraisal Created'),
        ('SELF_ASSESSMENT_SUBMITTED', 'Self-Assessment Submitted'),
        ('SUPERVISOR_ASSESSMENT_SUBMITTED', 'Supervisor Assessment Submitted'),
        ('RATING_CHANGED', 'Rating Changed'),
        ('COMMENT_CHANGED', 'Comment Changed'),
        ('STATUS_CHANGED', 'Status Changed'),
        # Configuration Changes
        ('TEMPLATE_CREATED', 'Template Created'),
        ('TEMPLATE_UPDATED', 'Template Updated'),
        ('WEIGHT_CHANGED', 'Weight Changed'),
        ('FORMULA_CHANGED', 'Formula Changed'),
        # Workflow
        ('RETURNED_FOR_REVISION', 'Returned for Revision'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('FINALIZED', 'Finalized'),
        ('REOPENED', 'Reopened'),
        # Security
        ('PERMISSION_DENIED', 'Permission Denied'),
        ('DATA_EXPORT', 'Data Export'),
        ('REPORT_GENERATED', 'Report Generated'),
    ]

    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_events')
    action = models.CharField(max_length=100, choices=ACTION_CHOICES)
    entity_type = models.CharField(max_length=100)
    entity_id = models.IntegerField(null=True, blank=True)
    previous_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    reason = models.TextField(blank=True)
    request_id = models.CharField(max_length=100, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['actor']),
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['action']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        actor_name = self.actor.get_full_name() if self.actor else 'System'
        return f"{actor_name} - {self.action} - {self.entity_type}"
