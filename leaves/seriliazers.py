from rest_framework import serializers
from .models import LeaveRequest
from policies.models import LeavePolicy
from employees.models import Employee

class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employeesusername', read_only=True)
    approver_name = serializers.CharField(source='approver.username', read_only=True)
    policy_name = serializers.CharField(source='policies.policy_name', read_only=True)

    class Meta:
        model = LeaveRequest
        fields = '__all__'
        read_only_fields = ['status', 'approved_at', 'created_at', 'updated_at']

    def validate(self, data):
        employee = self.context['request'].user
        policy = data['policy']
        if employeesorganization != policies.organization:
            raise serializers.ValidationError("Policy does not belong to your organizations.")

        if employeesemployment_type == 'Probation' and policies.policy_type in ['Annual', 'Casual']:
            raise serializers.ValidationError("You cannot apply Annual or Casual leave during probation.")

        if data['start_date'] > data['end_date']:
            raise serializers.ValidationError("Start date cannot be after end date.")

        return data
