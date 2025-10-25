from rest_framework import serializers
from .models import LeavePolicy
from employees.models import Employee

class LeavePolicySerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.username', read_only=True)

    class Meta:
        model = LeavePolicy
        fields = '__all__'
        read_only_fields = ['version', 'created_at', 'updated_at']

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['created_by'] = user
        validated_data['organization'] = user.organization
        policy = super().create(validated_data)
        return policy

    def update(self, instance, validated_data):
        change_desc = validated_data.pop('change_description', 'Policy updated')
        user = self.context['request'].user
        # create auto-version copy
        new_version = instance.create_new_version(change_desc, user)
        for attr, value in validated_data.items():
            setattr(new_version, attr, value)
        new_version.save()
        instance.is_active = False
        instance.save()
        return new_version
