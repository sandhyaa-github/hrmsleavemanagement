from rest_framework import serializers
from .models import LeavePolicy

class LeavePolicySerializer(serializers.ModelSerializer):
    created_by_name = serializers.SerializerMethodField()
    approved_by_name = serializers.SerializerMethodField()

    class Meta:
        model = LeavePolicy
        exclude = []  # or list all fields
        read_only_fields = ['version', 'created_at', 'updated_at', 'created_by', 'previous']

    def get_created_by_name(self, obj):
        return getattr(obj.created_by, 'username', None)

    def get_approved_by_name(self, obj):
        return getattr(obj.approved_by, 'username', None)

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['created_by'] = user
        validated_data['organization'] = getattr(user, 'organization', None)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        change_desc = validated_data.pop('change_description', 'Policy updated')
        user = self.context['request'].user
        new_version = instance.create_new_version(change_desc, user)
        for attr, val in validated_data.items():
            setattr(new_version, attr, val)
        new_version.save()
        instance.is_active = False
        instance.save()
        return new_version
