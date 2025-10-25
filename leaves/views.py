from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from hrmsleavemanagement.common.kafka_producer import publish
from .models import LeaveRequest
from .serializers import LeaveRequestSerializer
from django.utils import timezone

class LeaveRequestViewSet(viewsets.ModelViewSet):
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'is_hr_manager', False):
            return LeaveRequest.objects.filter(employee__organization=user.organization)
        # normal user: only their own leaves
        return LeaveRequest.objects.filter(employee__user=user)

    def perform_create(self, serializer):
        leave_request = serializer.save()
        publish('leave_events', {
            'event': 'leave_applied',
            'employee_id': leave_request.employee.user.id,
            'leave_id': leave_request.id
        })

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        leave = self.get_object()
        user = request.user
        # Approver must be assigned approver OR hr manager
        if user != leave.approver and not getattr(user, 'is_hr_manager', False):
            return Response({"error": "Not authorized to approve this leave"}, status=status.HTTP_403_FORBIDDEN)
        # Business rules: check accrual etc. (simplified)
        leave.status = 'Approved'
        leave.approved_at = timezone.now()
        leave.save()
        publish('leave_events', {'event': 'leave_approved', 'leave_id': leave.id, 'approved_by': user.id})
        return Response({"message": "Leave approved successfully"})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        leave = self.get_object()
        user = request.user
        if user != leave.approver and not getattr(user, 'is_hr_manager', False):
            return Response({"error": "Not authorized to reject this leave"}, status=status.HTTP_403_FORBIDDEN)
        reason = request.data.get('reason', '')
        leave.status = 'Rejected'
        leave.save()
        publish('leave_events', {'event': 'leave_rejected', 'leave_id': leave.id, 'rejected_by': user.id, 'reason': reason})
        return Response({"message": "Leave rejected"})
