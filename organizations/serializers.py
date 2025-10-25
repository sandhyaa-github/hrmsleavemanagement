from rest_framework import serializers
from .models import LeavePolicy, PolicyVersion, PolicyRule, ApprovalRoute

class PolicyRuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyRule
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class ApprovalRouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApprovalRoute
        fields = '__all__'
        read_only_fields = ['id']


class LeavePolicySerializer(serializers.ModelSerializer):
    rules = PolicyRuleSerializer(many=True, read_only=True)
    approval_routes = ApprovalRouteSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.first_name', read_only=True)
    
    class Meta:
        model = LeavePolicy
        fields = '__all__'
        read_only_fields = ['id', 'version', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Custom validation for policy creation"""
        
        # Validate days_allowed based on policy_type
        policy_type = data.get('policy_type')
        days_allowed = data.get('days_allowed')
        
        if policy_type == 'ANNUAL' and (days_allowed < 10 or days_allowed > 30):
            raise serializers.ValidationError("Annual leave must be between 10-30 days")
        
        if policy_type == 'SICK' and (days_allowed < 7 or days_allowed > 15):
            raise serializers.ValidationError("Sick leave must be between 7-15 days")
        
        if policy_type == 'CASUAL' and (days_allowed < 10 or days_allowed > 12):
            raise serializers.ValidationError("Casual leave must be between 10-12 days")
        
        # Validate carry forward only for Annual leave
        if policy_type != 'ANNUAL' and data.get('carry_forward_days', 0) > 0:
            raise serializers.ValidationError("Only Annual leave can have carry forward")
        
        # Validate encashment only for Annual leave
        if policy_type != 'ANNUAL' and data.get('encashment_days', 0) > 0:
            raise serializers.ValidationError("Only Annual leave can be encashed")
        
        return data


class PolicyCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating policy with rules and routes"""
    rules = PolicyRuleSerializer(many=True, required=False)
    approval_routes = ApprovalRouteSerializer(many=True, required=False)
    
    class Meta:
        model = LeavePolicy
        exclude = ['approved_by', 'approved_at']
        read_only_fields = ['id', 'version', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        rules_data = validated_data.pop('rules', [])
        routes_data = validated_data.pop('approval_routes', [])
        
        # Create policy
        policy = LeavePolicy.objects.create(**validated_data)
        
        # Create associated rules
        for rule_data in rules_data:
            PolicyRule.objects.create(policy=policy, **rule_data)
        
        # Create approval routes
        for route_data in routes_data:
            ApprovalRoute.objects.create(policy=policy, **route_data)
        
        return policy
    
    def update(self, instance, validated_data):
        rules_data = validated_data.pop('rules', None)
        routes_data = validated_data.pop('approval_routes', None)
        
        # Update policy fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update rules if provided
        if rules_data is not None:
            instance.rules.all().delete()
            for rule_data in rules_data:
                PolicyRule.objects.create(policy=instance, **rule_data)
        
        # Update routes if provided
        if routes_data is not None:
            instance.approval_routes.all().delete()
            for route_data in routes_data:
                ApprovalRoute.objects.create(policy=instance, **route_data)
        
        return instance


class PolicyVersionSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.first_name', read_only=True)
    
    class Meta:
        model = PolicyVersion
        fields = '__all__'
        read_only_fields = ['id', 'created_at']