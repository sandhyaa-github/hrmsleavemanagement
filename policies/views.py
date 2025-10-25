from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from hrmsleavemanagement.common.kafka_producer import publish
from .models import LeavePolicy
from .serializers import LeavePolicySerializer

class IsCHROOrHR(permissions.BasePermission):
    def has_permission(self, request, view):
        # you must provide user.is_chro or user.is_hr_manager flags on user model (or group perms)
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        if view.action == 'approve':
            return getattr(request.user, 'is_chro', False)
        return True

class LeavePolicyViewSet(viewsets.ModelViewSet):
    serializer_class = LeavePolicySerializer
    permission_classes = [permissions.IsAuthenticated, IsCHROOrHR]

    def get_queryset(self):
        user = self.request.user
        # assuming user.organization attr exists
        return LeavePolicy.objects.filter(organization=user.organization, is_active=True)

    def perform_create(self, serializer):
        policy = serializer.save()
        publish('policy_events', {'event': 'policy_created', 'policy_id': policy.id, 'organization_id': policy.organization.id})

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        policy = self.get_object()
        user = request.user
        if not getattr(user, 'is_chro', False):
            return Response({"error": "Only CHRO can approve policies"}, status=status.HTTP_403_FORBIDDEN)
        policy.approved_by = user
        policy.save()
        publish('policy_events', {'event': 'policy_approved', 'policy_id': policy.id, 'approved_by': user.id})
        return Response({"message": "Policy approved successfully"})
