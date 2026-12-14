from django.db import models
from django.contrib.auth.models import User
from appraisals.models import Appraisal


class ApprovalRecord(models.Model):
    ACTION_CHOICES = [
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('RETURNED', 'Returned for Revision'),
    ]

    appraisal = models.ForeignKey(Appraisal, on_delete=models.CASCADE, related_name='approval_records')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='approval_actions')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    decision = models.TextField(blank=True)
    previous_status = models.CharField(max_length=50, null=True, blank=True)
    new_status = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['appraisal']),
            models.Index(fields=['approver']),
        ]

    def __str__(self):
        return f"{self.appraisal.employee.get_full_name()} - {self.action} by {self.approver.get_full_name() if self.approver else 'Unknown'}"


class Notification(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('APPRAISAL_ASSIGNED', 'Appraisal Assigned'),
        ('SELF_SUBMITTED', 'Self-Assessment Submitted'),
        ('RETURNED_FOR_REVISION', 'Returned for Revision'),
        ('SUPERVISOR_SUBMITTED', 'Supervisor Assessment Submitted'),
        ('APPROVED', 'Approved'),
        ('FINALIZED', 'Finalized'),
        ('REOPENED', 'Reopened'),
        ('DEADLINE_REMINDER', 'Deadline Reminder'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    appraisal = models.ForeignKey(Appraisal, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications')
    type = models.CharField(max_length=50, choices=NOTIFICATION_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['appraisal']),
            models.Index(fields=['is_read', 'read_at']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.title}"


class SystemConfig(models.Model):
    CONFIG_KEY_CHOICES = [
        ('REQUIRE_DIRECTOR_APPROVAL', 'Require Director Approval'),
        ('ALLOW_REOPENING_BY', 'Allow Reopening By'),
        ('RESULT_RELEASE_POLICY', 'Result Release Policy'),
        ('SECTION_D_CONFIDENTIALITY', 'Section D Confidentiality'),
        ('SECTION_D_TIMING', 'Section D Timing'),
    ]

    key = models.CharField(max_length=100, choices=CONFIG_KEY_CHOICES, unique=True)
    value = models.JSONField(default=dict)
    description = models.TextField(blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='config_updates')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['key']

    def __str__(self):
        return f"{self.key}"
