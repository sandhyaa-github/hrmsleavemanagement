from django.db import models

# Create your models here.
from django.db import models
from organizations.models import Organization, Department
from employees.models import Employee

POLICY_TYPE_CHOICES = [
    ('Annual', 'Annual Leave'),
    ('Sick', 'Sick Leave'),
    ('Casual', 'Casual Leave'),
    ('Maternity', 'Maternity Leave'),
    ('Sabbatical', 'Sabbatical'),
    ('Unpaid', 'Unpaid Leave'),
]

RESET_OPTIONS = [
    ('Year', 'At Beginning of Year'),
    ('Anniversary', 'On Employment Anniversary'),
    ('None', 'No (Continuous)'),
]

class LeavePolicy(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='leave_policies')
    policy_name = models.CharField(max_length=150)
    version = models.CharField(max_length=10, default='v1.0')
    policy_type = models.CharField(max_length=50, choices=POLICY_TYPE_CHOICES)
    description = models.TextField(max_length=500, blank=True)
    location = models.CharField(max_length=100)
    applies_to = models.ManyToManyField(Department, related_name='applied_policies', blank=True)
    excludes = models.ManyToManyField(Department, related_name='excluded_policies', blank=True)
    entitlement = models.JSONField(default=dict, help_text="Example: {'Permanent': 20, 'Probation': 0, 'Contractual': 10}")
    reset_leave_counter = models.CharField(max_length=20, choices=RESET_OPTIONS, default='Year')
    employment_duration = models.CharField(max_length=20, default='6 Months')
    carry_forward = models.PositiveIntegerField(default=0)
    carry_forward_priority = models.BooleanField(default=False)
    encashment = models.PositiveIntegerField(default=0)
    encashment_priority = models.BooleanField(default=False)
    calculation_base = models.CharField(max_length=100, default='Per Day Wise Salary')
    multiplier = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    notice_period = models.PositiveIntegerField(default=0)
    limit_per_month = models.PositiveIntegerField(default=0)
    can_apply_previous = models.BooleanField(default=False)
    document_required = models.BooleanField(default=False)
    allow_multiple_day = models.BooleanField(default=True)
    allow_half_day = models.BooleanField(default=True)
    allow_comment = models.BooleanField(default=True)
    request_on_notice_period = models.BooleanField(default=False)
    approval_route = models.JSONField(default=list, help_text="List of approvers in sequence")
    change_description = models.TextField(blank=True, null=True)
    attachment = models.FileField(upload_to="policy_docs/", blank=True, null=True)
    created_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, related_name='policies_created')
    approved_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name='policies_approved')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.policy_name} ({self.organizations.name})"

    def create_new_version(self, change_desc, updated_by):
        version_number = float(self.version[1:]) + 0.1
        return LeavePolicy.objects.create(
            organization=self.organization,
            policy_name=self.policy_name,
            version=f"v{version_number:.1f}",
            policy_type=self.policy_type,
            description=self.description,
            location=self.location,
            entitlement=self.entitlement,
            approval_route=self.approval_route,
            created_by=updated_by,
            change_description=change_desc,
        )
