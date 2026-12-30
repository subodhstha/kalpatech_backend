from django.contrib.auth import authenticate, get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APITestCase

User = get_user_model()


@override_settings(ALLOWED_HOSTS=["localhost", "127.0.0.1", "testserver"])
class AdminPasswordResetPolicyTests(TestCase):
    def setUp(self):
        self.superuser = User.objects.create_superuser(
            username="policy_su",
            email="policy.su@example.com",
            password="SuperPassword!123",
        )
        self.staff_admin = User.objects.create_user(
            username="policy_staff",
            email="policy.staff@example.com",
            password="StaffPassword!123",
            is_staff=True,
            is_superuser=False,
            is_active=True,
        )
        self.target_user = User.objects.create_user(
            username="policy_target",
            email="policy.target@example.com",
            password="OldTargetPassword!123",
            is_staff=True,
            is_superuser=False,
            is_active=True,
        )

    def test_login_page_has_no_forgot_password_link(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"Forgotten your login credentials?", response.content)
        self.assertNotIn(b"/admin/password_reset/", response.content)

    def test_public_password_reset_routes_disabled(self):
        self.assertIn(self.client.get("/admin/password_reset/").status_code, (302, 404))
        self.assertEqual(
            self.client.post("/api/v1/admin/auth/password-reset/", {"email": "policy.su@example.com"}).status_code,
            404,
        )

    def test_superuser_can_reset_password_from_staff_accounts(self):
        self.client.force_login(self.superuser)
        pwd_url = f"/admin/auth/user/{self.target_user.pk}/password/"

        self.assertEqual(self.client.get(pwd_url).status_code, 200)
        resp = self.client.post(
            pwd_url,
            {
                "password1": "ResetBySuperuser!456",
                "password2": "ResetBySuperuser!456",
            },
        )
        self.assertEqual(resp.status_code, 302)

        self.target_user.refresh_from_db()
        self.assertTrue(self.target_user.password.startswith("pbkdf2_sha256$"))
        self.assertIsNotNone(
            authenticate(username="policy_target", password="ResetBySuperuser!456")
        )
        self.assertIsNone(
            authenticate(username="policy_target", password="OldTargetPassword!123")
        )

    def test_non_superuser_staff_cannot_reset_password(self):
        self.client.force_login(self.staff_admin)
        pwd_url = f"/admin/auth/user/{self.target_user.pk}/password/"

        self.assertEqual(self.client.get(pwd_url).status_code, 403)
        self.assertEqual(
            self.client.post(
                pwd_url,
                {
                    "password1": "UnauthorizedReset!456",
                    "password2": "UnauthorizedReset!456",
                },
            ).status_code,
            403,
        )
        self.assertIsNotNone(
            authenticate(username="policy_target", password="OldTargetPassword!123")
        )

    def test_submit_line_shows_cancel_instead_of_save_and_continue(self):
        self.client.force_login(self.superuser)
        for url in (
            f"/admin/auth/user/{self.target_user.pk}/change/",
            "/admin/blogs/blog/add/",
        ):
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200)
            self.assertIn(b"Cancel", resp.content)
            self.assertNotIn(b"Save &amp; Continue Editing", resp.content)
