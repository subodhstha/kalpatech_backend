from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APITestCase

from .models import AuditLog


class AuditLogAPITest(APITestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(
            username="audit-admin",
            email="audit-admin@example.com",
            password="StrongPassword123!",
        )
        self.audit_url = "/api/v1/admin/audit-logs/"
        self.accounts_url = "/api/v1/admin/accounts/"
        self.client.force_authenticate(user=self.admin)

    def test_account_admin_create_update_delete_are_audited(self):
        response = self.client.post(
            self.accounts_url,
            {
                "username": "managed-user",
                "email": "managed@example.com",
                "password": "AnotherStrongPassword123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user_id = response.data["id"]

        response = self.client.patch(
            f"{self.accounts_url}{user_id}/",
            {"email": "updated@example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(f"{self.accounts_url}{user_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        logs = list(AuditLog.objects.order_by("id"))
        self.assertEqual(
            [log.action for log in logs],
            ["create", "update", "delete"],
        )
        self.assertTrue(all(log.actor == self.admin for log in logs))
        self.assertEqual(logs[0].model_label, "auth.user")
        self.assertEqual(logs[0].object_id, str(user_id))
        self.assertIn("password", logs[0].changed_fields)
        self.assertEqual(logs[1].changed_fields, ["email"])

    def test_audit_list_is_available_to_admins(self):
        AuditLog.objects.create(
            actor=self.admin,
            action=AuditLog.Action.UPDATE,
            model_label="blogs.blog",
            object_id="8",
            changed_fields=["title"],
        )

        response = self.client.get(self.audit_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["model_label"], "blogs.blog")
        self.assertEqual(response.data["results"][0]["changed_fields"], ["title"])

    def test_audit_list_rejects_anonymous_requests(self):
        self.client.force_authenticate(user=None)

        response = self.client.get(self.audit_url)

        self.assertIn(
            response.status_code,
            [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN],
        )

    def test_failed_admin_write_does_not_create_audit_entry(self):
        response = self.client.post(
            self.accounts_url,
            {"username": "invalid-user"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(AuditLog.objects.count(), 0)
