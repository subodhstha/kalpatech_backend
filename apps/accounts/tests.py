import re

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    ALLOWED_HOSTS=["localhost", "127.0.0.1", "testserver"],
)
class AdminPasswordResetFlowTests(TestCase):
    def setUp(self):
        self.staff_admin = User.objects.create_user(
            username="reset_admin",
            email="reset.admin@example.com",
            password="OldStrongPassword!123",
            is_staff=True,
            is_active=True,
        )
        self.regular_user = User.objects.create_user(
            username="reset_regular",
            email="reset.regular@example.com",
            password="RegularPassword!123",
            is_staff=False,
            is_active=True,
        )
        self.inactive_admin = User.objects.create_user(
            username="reset_inactive",
            email="reset.inactive@example.com",
            password="InactivePassword!123",
            is_staff=True,
            is_active=False,
        )

    def test_login_page_shows_forgot_password_link(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"/admin/password_reset/", response.content)
        self.assertIn(b"Forgotten your login credentials?", response.content)

    def test_admin_ui_password_reset_success_and_single_use(self):
        mail.outbox = []
        resp = self.client.post(
            reverse("admin_password_reset"),
            {"email": "reset.admin@example.com"},
        )
        self.assertRedirects(resp, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["reset.admin@example.com"])
        self.assertTrue(
            any(ct == "text/html" for _, ct in mail.outbox[0].alternatives)
        )

        match = re.search(r"(/admin/reset/[^/\s]+/[^/\s]+/)", mail.outbox[0].body)
        self.assertIsNotNone(match, f"Reset URL not found in email: {mail.outbox[0].body}")
        reset_path = match.group(1)

        # GET confirm form
        get_confirm = self.client.get(reset_path)
        self.assertEqual(get_confirm.status_code, 200)
        self.assertTrue(get_confirm.context["validlink"])

        # POST new password
        post_confirm = self.client.post(
            reset_path,
            {
                "new_password1": "BrandNewAdminPass!456",
                "new_password2": "BrandNewAdminPass!456",
            },
        )
        self.assertRedirects(post_confirm, reverse("password_reset_complete"))

        self.staff_admin.refresh_from_db()
        self.assertTrue(self.staff_admin.password.startswith("pbkdf2_sha256$"))
        self.assertIsNotNone(
            authenticate(username="reset_admin", password="BrandNewAdminPass!456")
        )
        self.assertIsNone(
            authenticate(username="reset_admin", password="OldStrongPassword!123")
        )

        # Token cannot be reused
        reuse_get = self.client.get(reset_path)
        self.assertEqual(reuse_get.status_code, 200)
        self.assertFalse(reuse_get.context["validlink"])

    def test_no_email_enumeration_for_unknown_nonstaff_or_inactive(self):
        for target_email in (
            "unknown@example.com",
            "reset.regular@example.com",
            "reset.inactive@example.com",
        ):
            mail.outbox = []
            resp = self.client.post(
                reverse("admin_password_reset"),
                {"email": target_email},
            )
            self.assertRedirects(resp, reverse("password_reset_done"))
            self.assertEqual(len(mail.outbox), 0)

    def test_non_staff_and_inactive_tokens_rejected_in_ui(self):
        for user_obj in (self.regular_user, self.inactive_admin):
            uidb64 = urlsafe_base64_encode(force_bytes(user_obj.pk))
            token = default_token_generator.make_token(user_obj)
            path = reverse(
                "password_reset_confirm",
                kwargs={"uidb64": uidb64, "token": token},
            )
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 200)
            self.assertFalse(resp.context["validlink"])

    @override_settings(PASSWORD_RESET_TIMEOUT=-1)
    def test_expired_token_rejected_in_ui(self):
        uidb64 = urlsafe_base64_encode(force_bytes(self.staff_admin.pk))
        token = default_token_generator.make_token(self.staff_admin)
        path = reverse(
            "password_reset_confirm",
            kwargs={"uidb64": uidb64, "token": token},
        )
        resp = self.client.get(path)
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.context["validlink"])


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    ALLOWED_HOSTS=["localhost", "127.0.0.1", "testserver"],
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
)
class AdminPasswordResetAPITests(APITestCase):
    def setUp(self):
        cache.clear()
        self.staff_admin = User.objects.create_user(
            username="api_reset_admin",
            email="api.admin@example.com",
            password="ApiOldPassword!123",
            is_staff=True,
            is_active=True,
        )
        self.regular_user = User.objects.create_user(
            username="api_reset_regular",
            email="api.regular@example.com",
            password="ApiRegularPassword!123",
            is_staff=False,
            is_active=True,
        )
        self.request_url = reverse("admin-api-password-reset")
        self.confirm_url = reverse("admin-api-password-reset-confirm")

    def test_api_password_reset_full_flow_and_token_reuse_blocked(self):
        mail.outbox = []
        r_req = self.client.post(
            self.request_url,
            {"email": "api.admin@example.com"},
            format="json",
        )
        self.assertEqual(r_req.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 1)

        match = re.search(r"/admin/reset/([^/\s]+)/([^/\s]+)/", mail.outbox[0].body)
        self.assertIsNotNone(match)
        uid, token = match.group(1), match.group(2)

        r_confirm = self.client.post(
            self.confirm_url,
            {
                "uid": uid,
                "token": token,
                "new_password": "ApiNewPassword!456",
                "confirm_password": "ApiNewPassword!456",
            },
            format="json",
        )
        self.assertEqual(r_confirm.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(
            authenticate(username="api_reset_admin", password="ApiNewPassword!456")
        )

        # Token reuse rejected
        r_reuse = self.client.post(
            self.confirm_url,
            {
                "uid": uid,
                "token": token,
                "new_password": "AnotherPassword!789",
                "confirm_password": "AnotherPassword!789",
            },
            format="json",
        )
        self.assertEqual(r_reuse.status_code, status.HTTP_400_BAD_REQUEST)

    def test_api_unauthorized_non_staff_cannot_reset(self):
        mail.outbox = []
        r_req = self.client.post(
            self.request_url,
            {"email": "api.regular@example.com"},
            format="json",
        )
        self.assertEqual(r_req.status_code, status.HTTP_200_OK)
        self.assertEqual(len(mail.outbox), 0)

        uid = urlsafe_base64_encode(force_bytes(self.regular_user.pk))
        token = default_token_generator.make_token(self.regular_user)
        r_confirm = self.client.post(
            self.confirm_url,
            {
                "uid": uid,
                "token": token,
                "new_password": "ApiNewPassword!456",
                "confirm_password": "ApiNewPassword!456",
            },
            format="json",
        )
        self.assertEqual(r_confirm.status_code, status.HTTP_400_BAD_REQUEST)

    def test_api_invalid_token_and_weak_password_rejected(self):
        uid = urlsafe_base64_encode(force_bytes(self.staff_admin.pk))
        r_bad_tok = self.client.post(
            self.confirm_url,
            {
                "uid": uid,
                "token": "invalid-token",
                "new_password": "ApiNewPassword!456",
                "confirm_password": "ApiNewPassword!456",
            },
            format="json",
        )
        self.assertEqual(r_bad_tok.status_code, status.HTTP_400_BAD_REQUEST)

        token = default_token_generator.make_token(self.staff_admin)
        r_weak = self.client.post(
            self.confirm_url,
            {
                "uid": uid,
                "token": token,
                "new_password": "123",
                "confirm_password": "123",
            },
            format="json",
        )
        self.assertEqual(r_weak.status_code, status.HTTP_400_BAD_REQUEST)
