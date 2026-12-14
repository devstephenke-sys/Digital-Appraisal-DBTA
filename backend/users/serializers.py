from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Department, JobRole, UserProfile, SupervisorAssignment


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name', 'code', 'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class JobRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobRole
        fields = ['id', 'name', 'code', 'description', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'full_name', 'is_active']
        read_only_fields = ['id']

    def get_full_name(self, obj):
        return obj.get_full_name()


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    supervisor_name = serializers.SerializerMethodField()
    department_name = serializers.SerializerMethodField()
    job_role_name = serializers.SerializerMethodField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'user', 'employee_id', 'department', 'department_name',
            'job_role', 'job_role_name', 'supervisor', 'supervisor_name',
            'hire_date', 'employment_status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_supervisor_name(self, obj):
        if obj.supervisor:
            return obj.supervisor.get_full_name()
        return None
    
    def get_department_name(self, obj):
        if obj.department:
            return obj.department.name
        return None
    
    def get_job_role_name(self, obj):
        if obj.job_role:
            return obj.job_role.name
        return None


class UserProfileDetailSerializer(UserProfileSerializer):
    user = UserSerializer()
    supervisor = UserSerializer(read_only=True)
    department = DepartmentSerializer(read_only=True)
    job_role = JobRoleSerializer(read_only=True)
    
    class Meta(UserProfileSerializer.Meta):
        fields = UserProfileSerializer.Meta.fields


class SupervisorAssignmentSerializer(serializers.ModelSerializer):
    supervisor_name = serializers.SerializerMethodField()
    employee_name = serializers.SerializerMethodField()
    
    class Meta:
        model = SupervisorAssignment
        fields = [
            'id', 'supervisor', 'supervisor_name', 'employee', 'employee_name',
            'effective_date', 'end_date', 'is_primary', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']
    
    def get_supervisor_name(self, obj):
        return obj.supervisor.get_full_name()
    
    def get_employee_name(self, obj):
        return obj.employee.get_full_name()
