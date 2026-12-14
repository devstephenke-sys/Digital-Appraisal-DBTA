from django.contrib import admin
from .models import Department, JobRole, UserProfile, SupervisorAssignment


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code']


@admin.register(JobRole)
class JobRoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'code']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'employee_id', 'department', 'job_role', 'supervisor', 'employment_status']
    list_filter = ['employment_status', 'department', 'job_role']
    search_fields = ['user__first_name', 'user__last_name', 'employee_id']
    raw_id_fields = ['user', 'supervisor']


@admin.register(SupervisorAssignment)
class SupervisorAssignmentAdmin(admin.ModelAdmin):
    list_display = ['supervisor', 'employee', 'effective_date', 'end_date', 'is_primary']
    list_filter = ['is_primary']
    raw_id_fields = ['supervisor', 'employee']
