from rest_framework import serializers
from .models import LeaveRequest, Employee
from policies.models import LeavePolicy
from django.utils import timezone

class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_username = serializers.CharField(source='employee.user.username', read_only=True)
    approver_username = serializers.CharField(source='approver.username', read_only=True)
    policy_name = serializers.CharField(source='policy.policy_name', read_only=True)

    class Meta:
        model = LeaveRequest
        fields = '__all__'
        read_only_fields = ['status', 'approved_at', 'applied_at', 'request_uuid']

    def validate(self, data):
        request = self.context['request']
        user = request.user
        # map user to Employee
        try:
            employee = user.employee_profile
        except Employee.DoesNotExist:
            raise serializers.ValidationError("Employee profile not found for user.")
        # policy checks
        policy = data.get('policy') or (self.instance and self.instance.policy)
        if policy.organization != employee.organization:
            raise serializers.ValidationError("Policy does not belong to your organization.")
        # employment type checks
        if employee.employment_type.lower() == 'probation' and policy.policy_type in ['Annual', 'Casual']:
            raise serializers.ValidationError("You cannot apply Annual or Casual leave during probation.")
        start = data.get('start_date')
        end = data.get('end_date')
        if start and end and start > end:
            raise serializers.ValidationError("Start date cannot be after end date.")
        # documentation required
        total_days = data.get('total_days', 0)
        if policy.document_required and float(total_days) > 0 and not data.get('attachment'):
            raise serializers.ValidationError("This policy requires supporting document(s).")
        # sick leave docs > 3 days
        if policy.policy_type.lower() == 'sick' and float(total_days) > 3 and not data.get('attachment'):
            raise serializers.ValidationError("Sick leave > 3 days requires documentation.")
        # accrual and encashment checks can be added here (requires accrual table)
        return data

    def create(self, validated_data):
        # set employee from request
        request = self.context['request']
        employee = request.user.employee_profile
        validated_data['employee'] = employee
        # default approver is manager
        if employee.manager and hasattr(employee.manager, 'user'):
            validated_data['approver'] = employee.manager.user
        # compute total_days if missing
        if 'total_days' not in validated_data:
            sd = validated_data['start_date']
            ed = validated_data['end_date']
            validated_data['total_days'] = (ed - sd).days + 1
        lr = super().create(validated_data)
        return lr
