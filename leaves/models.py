# policies/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
import uuid

User = settings.AUTH_USER_MODEL

class Organization(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class LeavePolicy(models.Model):
    # Multi-tenant
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='policies')

    # Core fields
    policy_name = models.CharField(max_length=200)
    policy_type = models.CharField(max_length=50)  # e.g., Annual, Sick, Casual
    description = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=128, blank=True, null=True)
    applies_to = models.JSONField(default=list, blank=True)  # list of role/names
    excludes = models.JSONField(default=list, blank=True)
    entitlement_days = models.DecimalField(max_digits=5, decimal_places=1, default=0)  # e.g., 20
    carry_forward_days = models.IntegerField(default=0)
    encashment_days = models.IntegerField(default=0)
    encashment_allowed = models.BooleanField(default=False)
    carry_forward_priority = models.BooleanField(default=False)
    encashment_priority = models.BooleanField(default=False)
    calculation_base = models.CharField(max_length=64, blank=True, null=True)
    multiplier = models.DecimalField(max_digits=4, decimal_places=2, default=1.0)
    notice_period_days = models.IntegerField(default=0)
    limit_per_month = models.IntegerField(default=0)
    allow_backdate = models.BooleanField(default=False)
    document_required = models.BooleanField(default=False)
    allow_multiple_day = models.BooleanField(default=True)
    allow_half_day = models.BooleanField(default=True)
    allow_comment = models.BooleanField(default=True)
    request_on_notice_period = models.BooleanField(default=False)
    approval_route = models.JSONField(default=list, blank=True)  # e.g. ["Manager","Department Head","HR"]
    is_active = models.BooleanField(default=True)

    # Versioning
    version = models.CharField(max_length=50, default="v1.0")
    previous = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='next_versions')
    change_description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, related_name='created_policies', on_delete=models.SET_NULL, null=True)
    approved_by = models.ForeignKey(User, related_name='approved_policies', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    attached_documents = models.JSONField(default=list, blank=True)  # file metadata list

    def __str__(self):
        return f"{self.policy_name} ({self.version})"

    def create_new_version(self, change_description, user):
        # Auto incremental versioning: v1.0 -> v1.1 -> v1.2 ...
        try:
            prefix, num = self.version.split('v')[-1].split('.', 1)
            major, minor = map(int, (self.version.lstrip('v').split('.')))
            minor += 1
        except Exception:
            major, minor = 1, 1
        new_version_str = f"v{major}.{minor}"
        # clone
        clone = LeavePolicy.objects.create(
            organization=self.organization,
            policy_name=self.policy_name,
            policy_type=self.policy_type,
            description=self.description,
            location=self.location,
            applies_to=self.applies_to,
            excludes=self.excludes,
            entitlement_days=self.entitlement_days,
            carry_forward_days=self.carry_forward_days,
            encashment_days=self.encashment_days,
            encashment_allowed=self.encashment_allowed,
            carry_forward_priority=self.carry_forward_priority,
            encashment_priority=self.encashment_priority,
            calculation_base=self.calculation_base,
            multiplier=self.multiplier,
            notice_period_days=self.notice_period_days,
            limit_per_month=self.limit_per_month,
            allow_backdate=self.allow_backdate,
            document_required=self.document_required,
            allow_multiple_day=self.allow_multiple_day,
            allow_half_day=self.allow_half_day,
            allow_comment=self.allow_comment,
            request_on_notice_period=self.request_on_notice_period,
            approval_route=self.approval_route,
            is_active=True,
            version=new_version_str,
            previous=self,
            change_description=change_description,
            created_by=user
        )
        return clone
