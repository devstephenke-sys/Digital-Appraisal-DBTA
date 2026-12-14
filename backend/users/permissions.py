from rest_framework import permissions


class IsEmployee(permissions.BasePermission):
    """
    Permission to check if user is an employee.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and hasattr(request.user, 'profile')


class IsSupervisor(permissions.BasePermission):
    """
    Permission to check if user is a supervisor.
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            hasattr(request.user, 'profile') and
            request.user.profile.job_role and
            request.user.profile.job_role.name.upper() == 'SUPERVISOR'
        )


class IsDirector(permissions.BasePermission):
    """
    Permission to check if user is a director/superadmin.
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_superuser or 
             (hasattr(request.user, 'profile') and
              request.user.profile.job_role and
              request.user.profile.job_role.name.upper() == 'DIRECTOR'))
        )


class IsOwnerOrSupervisorOrDirector(permissions.BasePermission):
    """
    Object-level permission to allow:
    - Owners to access their own objects
    - Supervisors to access objects of their assigned employees
    - Directors to access all objects
    """
    def has_object_permission(self, request, view, obj):
        # Directors can access everything
        if request.user.is_superuser:
            return True
        
        # Check if user has a profile
        if not hasattr(request.user, 'profile'):
            return False
        
        # Directors can access everything
        if request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'DIRECTOR':
            return True
        
        # Owners can access their own objects
        if hasattr(obj, 'employee') and obj.employee == request.user:
            return True
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        if hasattr(obj, 'author') and obj.author == request.user:
            return True
        if hasattr(obj, 'evaluator') and obj.evaluator == request.user:
            return True
        
        # Supervisors can access objects of their assigned employees
        if request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'SUPERVISOR':
            if hasattr(obj, 'employee') and obj.employee.profile.supervisor == request.user:
                return True
            if hasattr(obj, 'supervisor') and obj.supervisor == request.user:
                return True
        
        return False


class IsOwner(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to access it.
    """
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'employee') and obj.employee == request.user:
            return True
        if hasattr(obj, 'user') and obj.user == request.user:
            return True
        if hasattr(obj, 'author') and obj.author == request.user:
            return True
        if hasattr(obj, 'evaluator') and obj.evaluator == request.user:
            return True
        return False


class IsSupervisorOfEmployee(permissions.BasePermission):
    """
    Object-level permission to allow supervisors to access objects of their assigned employees.
    """
    def has_object_permission(self, request, view, obj):
        if not hasattr(request.user, 'profile'):
            return False
        
        if request.user.profile.job_role and request.user.profile.job_role.name.upper() == 'SUPERVISOR':
            if hasattr(obj, 'employee') and obj.employee.profile.supervisor == request.user:
                return True
            if hasattr(obj, 'supervisor') and obj.supervisor == request.user:
                return True
        
        return False
