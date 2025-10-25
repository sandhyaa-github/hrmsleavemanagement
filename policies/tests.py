from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.contrib.auth import get_user_model
from organization.models import Organization
from policy.models import LeavePolicy

User = get_user_model()

class LeavePolicyTestCase(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="Acme Inc", domain="acme.com")
        self.user = User.objects.create_user(
            username="hr_manager", password="test123", is_hr_manager=True, organization=self.org
        )
        self.policy = LeavePolicy.objects.create(
            organization=self.org,
            policy_name="Annual Leave Policy",
            policy_type="Annual",
            description="Annual leave rules",
            location="Remote",
            created_by=self.user
        )

    def test_policy_created(self):
        self.assertEqual(LeavePolicy.objects.count(), 1)
        self.assertEqual(self.policy.policy_name, "Annual Leave Policy")
