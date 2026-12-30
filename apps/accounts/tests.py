from django.test import TestCase

# Create your tests here.


class DjangoAdminUserSecurityTests(TestCase):
    def setUp(self):
        self.superuser = User.objects.create_superuser(
            username="admin_super",
            email="admin_super@kalpatech.com",
            password="SuperStrongPassword123!",
        )
        self.staff_with_perms = User.objects.create_user(
            username="staff_with_perms",
            email="staff_perms@kalpatech.com",
            password="StaffStrongPassword123!",
            is_staff=True,
        )
        # Grant all auth.user permissions to staff user to verify superuser-only enforcement
        user_perms = Permission.objects.filter(
            content_type__app_label="auth",
            content_type__model="user",
        )
        self.staff_with_perms.user_permissions.set(user_perms)

        self.target_user = User.objects.create_user(
            username="employee1",
            email="employee1@kalpatech.com",
            password="EmployeePassword123!",
        )

    def test_staff_user_with_user_permissions_is_rejected_from_user_admin(self):
        self.client.force_login(self.staff_with_perms)

        urls = [
            "/admin/auth/user/",
            "/admin/auth/user/add/",
            f"/admin/auth/user/{self.target_user.pk}/change/",
            f"/admin/auth/user/{self.target_user.pk}/delete/",
            f"/admin/auth/user/{self.target_user.pk}/password/",
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(
                resp.status_code,
                status.HTTP_403_FORBIDDEN,
                f"Expected 403 for GET {url}",
            )

        # POST password change must also be rejected
        pw_post = self.client.post(
            f"/admin/auth/user/{self.target_user.pk}/password/",
            {
                "password1": "NewPassword123!",
                "password2": "NewPassword123!",
            },
        )
        self.assertEqual(pw_post.status_code, status.HTTP_403_FORBIDDEN)

    def test_superuser_can_access_user_admin_and_change_password(self):
        self.client.force_login(self.superuser)

        resp = self.client.get("/admin/auth/user/")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

        pw_resp = self.client.post(
            f"/admin/auth/user/{self.target_user.pk}/password/",
            {
                "password1": "AdminSetPassword999!",
                "password2": "AdminSetPassword999!",
            },
        )
        self.assertEqual(pw_resp.status_code, status.HTTP_302_FOUND)
        self.target_user.refresh_from_db()
        self.assertTrue(
            self.target_user.check_password("AdminSetPassword999!")
        )
