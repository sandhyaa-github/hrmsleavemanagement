from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from hrmsleavemanagement.leaves.serializers import LeaveRequestSerializer
from .models import LeaveRequest
from kafka import KafkaProducer
import json
from django.utils import timezone

producer = KafkaProducer(bootstrap_servers=['localhost:9092'],
                         value_serializer=lambda v: json.dumps(v).encode('utf-8'))

class LeaveRequestViewSet(viewsets.ModelViewSet):
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_hr_manager:
            return LeaveRequest.objects.filter(employee__organization=user.organization)
        return LeaveRequest.objects.filter(employee=user)

    def perform_create(self, serializer):
        leave_request = serializer.save(employee=self.request.user)
        # Kafka notification
        producer.send('leave_events', {
            'event': 'leave_applied',
            'employee_id': self.request.user.id,
            'leave_id': leave_request.id
        })
        producer.flush()

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        leave = self.get_object()
        if request.user != leave.approver and not request.user.is_hr_manager:
            return Response({"error": "Not authorized to approve this leave"}, status=403)
        leave.status = 'Approved'
        leave.approved_at = timezone.now()
        leave.save()
        producer.send('leave_events', {'event': 'leave_approved', 'leave_id': leave.id})
        return Response({"message": "Leave approved successfully"})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        leave = self.get_object()
        leave.status = 'Rejected'
        leave.save()
        producer.send('leave_events', {'event': 'leave_rejected', 'leave_id': leave.id})
        return Response({"message": "Leave rejected"})
