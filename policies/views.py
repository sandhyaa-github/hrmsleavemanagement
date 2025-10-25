from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import LeavePolicy
from .serializers import LeavePolicySerializer
from kafka import KafkaProducer
import json

producer = KafkaProducer(bootstrap_servers=['localhost:9092'],
                         value_serializer=lambda v: json.dumps(v).encode('utf-8'))

class LeavePolicyViewSet(viewsets.ModelViewSet):
    serializer_class = LeavePolicySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return LeavePolicy.objects.filter(organization=user.organization, is_active=True)

    def perform_create(self, serializer):
        policy = serializer.save()
        producer.send('policy_events', {'event': 'policy_created', 'policy_id': policy.id})
        producer.flush()

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        policy = self.get_object()
        user = request.user
        if not user.is_chro:
            return Response({"error": "Only CHRO can approve policies"}, status=403)
        policy.approved_by = user
        policy.save()
        producer.send('policy_events', {'event': 'policy_approved', 'policy_id': policy.id})
        return Response({"message": "Policy approved successfully"})
