from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import AbstractUser
from organizations.models import Organization, Department

EMPLOYMENT_TYPE = (
    ('Permanent', 'Permanent'),
    ('Probation', 'Probation'),
    ('Contractual', 'Contractual'),
)

class Employee(AbstractUser):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='employees')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    employment_type = models.CharField(max_length=50, choices=EMPLOYMENT_TYPE, default='Permanent')
    joining_date = models.DateField(null=True, blank=True)
    manager = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subordinates')
    is_hr_manager = models.BooleanField(default=False)
    is_chro = models.BooleanField(default=False)
    notice_period_status = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} ({self.organizations.name})"
