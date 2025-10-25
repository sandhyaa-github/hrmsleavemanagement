from rest_framework import permissions

class IsHRManagerOrReadOnly(permissions.BasePermission):
    """
    Only HR Manager or CHRO can create/edit policies.
    Others can only view.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return hasattr(request.user, 'is_hr_manager') and request.user.is_hr_manager or request.user.is_chro
