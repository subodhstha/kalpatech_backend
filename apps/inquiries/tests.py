from django.test import TestCase
from django.contrib.auth import get_user_model

from rest_framework import status

from rest_framework.test import APITestCase

from .models import Inquiry


class InquiryAPITest(APITestCase):

    def setUp(self):

        User = get_user_model()

        self.admin_user = User.objects.create_superuser(
            username="testadmin",
            email="admin@example.com",
            password="TestPassword123!",
        )

        self.public_url = "/api/v1/inquiries/"

        self.admin_url = "/api/v1/admin/inquiries/"

        self.data = {
            "name": "Test User",
            "email": "test@example.com",
            "phone": "9800000000",
            "subject": "Web Development",
            "message": "I need a professional website.",
        }

    def test_create_inquiry(self):

        response = self.client.post(
            self.public_url,
            self.data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(Inquiry.objects.count(), 1)

        self.assertEqual(
            Inquiry.objects.first().status,
            Inquiry.Status.NEW,
        )

    def test_invalid_inquiry(self):

        data = {
            **self.data,
            "email": "invalid-email",
            "message": "Hi",
        }

        response = self.client.post(
            self.public_url,
            data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(Inquiry.objects.count(), 0)

    def test_public_cannot_read_inquiries(self):

        response = self.client.get(
            self.public_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def test_unauthorized_admin_access(self):

        response = self.client.get(self.admin_url)

        self.assertIn(
            response.status_code,
            [
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
            ],
        )

    def test_admin_crud(self):

        self.client.force_authenticate(
            user=self.admin_user
        )

        # CREATE
        response = self.client.post(
            self.admin_url,
            self.data,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        inquiry_id = response.data["id"]

        detail_url = (
            f"{self.admin_url}{inquiry_id}/"
        )

        # READ
        response = self.client.get(detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        # UPDATE
        response = self.client.patch(
            detail_url,
            {"status": "resolved"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            Inquiry.objects.get(id=inquiry_id).status,
            "resolved",
        )

        # DELETE
        response = self.client.delete(detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertFalse(
            Inquiry.objects.filter(
                id=inquiry_id
            ).exists()
        )