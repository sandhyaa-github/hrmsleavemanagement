from rest_framework import permissions

class IsHRManagerOrAdmin(permissions.BasePermission):
    """
    Permission to check if user is HR Manager, CHRO or Admin
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        if not hasattr(request.user, 'employee_profile'):
            return False
        
        employee = request.user.employee_profile
        return employee.role in ['HR_MANAGER', 'CHRO', 'ADMIN']


class IsPolicyCreator(permissions.BasePermission):
    """
    Permission to check if user created the policy
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        
        if not hasattr(request.user, 'employee_profile'):
            return False
        
        return obj.created_by == request.user.employee_profile


class IsLeaveOwnerOrApprover(permissions.BasePermission):
    """
    Permission to check if user is leave owner or approver
    """
    def has_object_permission(self, request, view, obj):
        if not hasattr(request.user, 'employee_profile'):
            return False
        
        employee = request.user.employee_profile
        
        # Owner can view their own leaves
        if obj.employee == employee:
            return True
        
        # Current approver can view and approve
        if obj.current_approver == employee:
            return True
        
        # HR can view all leaves
        if employee.role in ['HR_MANAGER', 'CHRO', 'ADMIN']:
            return True
        
        return False


class IsSameOrganization(permissions.BasePermission):
    """
    Permission to check if user belongs to same organization
    """
    def has_object_permission(self, request, view, obj):
        if not hasattr(request.user, 'employee_profile'):
            return False
        
        employee = request.user.employee_profile
        
        # Check organization based on object type
        if hasattr(obj, 'organization'):
            return obj.organization == employee.organization
        elif hasattr(obj, 'employee'):
            return obj.employee.organization == employee.organization
        
        return False