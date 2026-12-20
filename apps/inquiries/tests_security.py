from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.careers.models import Job
from apps.inquiries.models import Inquiry

User = get_user_model()


class SecurityAndValidationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            username="secadmin",
            email="secadmin@example.com",
            password="StrongPassword123!",
            is_staff=True,
            is_superuser=True,
        )
        self.regular_user = User.objects.create_user(
            username="regularuser",
            email="user@example.com",
            password="StrongPassword123!",
            is_staff=False,
        )
        self.inquiry_url = reverse("inquiry-create")
        self.inquiry_list_url = reverse("inquiry-list")
        self.job = Job.objects.create(
            title="Backend Engineer",
            slug="backend-engineer",
            department="Engineering",
            location="Remote",
            employment_type="Full-time",
            description="Build secure APIs.",
            requirements="Python, Django",
            responsibilities="Backend development",
            deadline=timezone.localdate() + timedelta(days=10),
            is_published=True,
        )

    def test_valid_inquiry_submission(self):
        response = self.client.post(
            self.inquiry_url,
            {
                "name": "Alice Smith",
                "email": "alice@example.com",
                "country_code": "+977",
                "phone": "9800000000",
                "subject": "Project Inquiry",
                "message": "We would like to discuss a new backend project.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_missing_fields_returns_consistent_error(self):
        response = self.client.post(self.inquiry_url, {}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)
        self.assertEqual(response.data["error"]["code"], "validation_error")

    def test_invalid_phone_and_email_rejected(self):
        response = self.client.post(
            self.inquiry_url,
            {
                "name": "Bob",
                "email": "not-an-email",
                "phone": "abc-123-!@#",
                "subject": "Hello",
                "message": "This is a valid length message.",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data["error"]["details"])
        self.assertIn("phone", response.data["error"]["details"])

    def test_xss_payload_rejected(self):
        response = self.client.post(
            self.inquiry_url,
            {
                "name": "<script>alert('xss')</script>",
                "email": "alice@example.com",
                "country_code": "+977",
                "phone": "9800000000",
                "subject": "javascript:alert(1)",
                "message": "Hello <img src=x onerror=alert(1)> world",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        details = response.data["error"]["details"]
        self.assertIn("name", details)
        self.assertIn("subject", details)
        self.assertIn("message", details)

    def test_unauthorized_access_rejected(self):
        response = self.client.get(self.inquiry_list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["error"]["code"], "not_authenticated")

        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get(self.inquiry_list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data["error"]["code"], "permission_denied")

    def test_invalid_pdf_upload_rejected(self):
        fake_pdf = SimpleUploadedFile(
            "malicious.pdf",
            b"<script>alert(1)</script>",
            content_type="application/pdf",
        )
        response = self.client.post(
            reverse("job-application-create"),
            {
                "job": self.job.pk,
                "full_name": "Jane Doe",
                "email": "jane@example.com",
                "country_code": "+977",
            "phone": "9811111111",
                "cover_letter": "I am interested in this role.",
                "cv": fake_pdf,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cv", response.data["error"]["details"])

    def test_duplicate_job_application_rejected(self):
        valid_pdf = SimpleUploadedFile(
            "resume.pdf",
            b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF",
            content_type="application/pdf",
        )
        payload = {
            "job": self.job.pk,
            "full_name": "Jane Doe",
            "email": "jane.dup@example.com",
            "country_code": "+977",
            "phone": "9811111111",
            "cover_letter": "I am interested in this role.",
            "cv": valid_pdf,
        }
        first = self.client.post(reverse("job-application-create"), payload, format="multipart")
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)

        valid_pdf_2 = SimpleUploadedFile(
            "resume2.pdf",
            b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF",
            content_type="application/pdf",
        )
        payload["cv"] = valid_pdf_2
        second = self.client.post(reverse("job-application-create"), payload, format="multipart")
        self.assertEqual(second.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", second.data["error"]["details"])

    def test_inquiry_invalid_status_transition(self):
        inquiry = Inquiry.objects.create(
            name="Test User",
            email="test@example.com",
            subject="Support",
            message="Need help with my account.",
            status=Inquiry.Status.RESOLVED,
        )
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(
            reverse("inquiry-detail", kwargs={"pk": inquiry.pk}),
            {"status": Inquiry.Status.NEW},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("status", response.data["error"]["details"])
