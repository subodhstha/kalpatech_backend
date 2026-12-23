import io
import json
from datetime import timedelta
from unittest.mock import MagicMock, patch

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Job, JobApplication


class JobApplicationRateLimitTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.job1 = Job.objects.create(
            title="Backend Engineer",
            slug="backend-engineer",
            department="Engineering",
            location="Remote",
            employment_type="Full-time",
            description="Build APIs",
            requirements="Python/Django",
            responsibilities="Ship features",
            deadline=timezone.localdate() + timedelta(days=30),
            is_published=True,
        )
        self.job2 = Job.objects.create(
            title="Frontend Engineer",
            slug="frontend-engineer",
            department="Engineering",
            location="Remote",
            employment_type="Full-time",
            description="Build UIs",
            requirements="React/Next.js",
            responsibilities="Ship UI",
            deadline=timezone.localdate() + timedelta(days=30),
            is_published=True,
        )
        self.url = reverse("job-application-create")

    def _make_payload(self, job, email="applicant@example.com", **extra):
        cv = SimpleUploadedFile(
            "resume.pdf",
            b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF",
            content_type="application/pdf",
        )
        data = {
            "job": job.id,
            "full_name": "Test Applicant",
            "email": email,
            "cv": cv,
        }
        data.update(extra)
        return data

    def test_rate_limit_allows_five_and_blocks_sixth(self):
        for i in range(5):
            resp = self.client.post(
                self.url,
                self._make_payload(self.job1, email=f"user{i}@example.com"),
                format="multipart",
                REMOTE_ADDR="203.0.113.10",
            )
            self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

        resp = self.client.post(
            self.url,
            self._make_payload(self.job1, email="user5@example.com"),
            format="multipart",
            REMOTE_ADDR="203.0.113.10",
        )
        self.assertEqual(resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_spoofed_x_forwarded_for_is_ignored_without_trusted_proxy(self):
        for i in range(5):
            resp = self.client.post(
                self.url,
                self._make_payload(self.job1, email=f"spoof{i}@example.com"),
                format="multipart",
                REMOTE_ADDR="198.51.100.5",
                HTTP_X_FORWARDED_FOR=f"10.0.0.{i + 1}",
            )
            self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

        resp = self.client.post(
            self.url,
            self._make_payload(self.job1, email="spoof5@example.com"),
            format="multipart",
            REMOTE_ADDR="198.51.100.5",
            HTTP_X_FORWARDED_FOR="10.0.0.99",
        )
        self.assertEqual(resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    @override_settings(TRUSTED_PROXIES=["10.0.0.1"])
    def test_trusted_proxy_uses_client_ip_from_x_forwarded_for(self):
        for i in range(5):
            resp = self.client.post(
                self.url,
                self._make_payload(self.job1, email=f"proxied{i}@example.com"),
                format="multipart",
                REMOTE_ADDR="10.0.0.1",
                HTTP_X_FORWARDED_FOR="203.0.113.50",
            )
            self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

        # Different client IP behind same trusted proxy should not be blocked
        resp = self.client.post(
            self.url,
            self._make_payload(self.job1, email="other@example.com"),
            format="multipart",
            REMOTE_ADDR="10.0.0.1",
            HTTP_X_FORWARDED_FOR="203.0.113.51",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_duplicate_application_for_same_job_is_rejected(self):
        resp1 = self.client.post(
            self.url,
            self._make_payload(self.job1, email="dup@example.com"),
            format="multipart",
            REMOTE_ADDR="203.0.113.20",
        )
        self.assertEqual(resp1.status_code, status.HTTP_201_CREATED)

        resp2 = self.client.post(
            self.url,
            self._make_payload(self.job1, email="DUP@example.com"),
            format="multipart",
            REMOTE_ADDR="203.0.113.21",
        )
        self.assertEqual(resp2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(JobApplication.objects.filter(job=self.job1).count(), 1)

    def test_same_email_can_apply_to_different_jobs(self):
        resp1 = self.client.post(
            self.url,
            self._make_payload(self.job1, email="multi@example.com"),
            format="multipart",
            REMOTE_ADDR="203.0.113.30",
        )
        resp2 = self.client.post(
            self.url,
            self._make_payload(self.job2, email="multi@example.com"),
            format="multipart",
            REMOTE_ADDR="203.0.113.31",
        )
        self.assertEqual(resp1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp2.status_code, status.HTTP_201_CREATED)

    @override_settings(TURNSTILE_SECRET_KEY="test-secret")
    def test_turnstile_missing_token_fails(self):
        resp = self.client.post(
            self.url,
            self._make_payload(self.job1, email="bot@example.com"),
            format="multipart",
            REMOTE_ADDR="203.0.113.40",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    @override_settings(TURNSTILE_SECRET_KEY="test-secret")
    @patch("apps.careers.serializers.urllib.request.urlopen")
    def test_turnstile_invalid_token_fails(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"success": False}).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        resp = self.client.post(
            self.url,
            self._make_payload(
                self.job1, email="bot2@example.com", turnstile_token="bad-token"
            ),
            format="multipart",
            REMOTE_ADDR="203.0.113.41",
        )
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    @override_settings(TURNSTILE_SECRET_KEY="test-secret")
    @patch("apps.careers.serializers.urllib.request.urlopen")
    def test_turnstile_valid_token_succeeds(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"success": True}).encode("utf-8")
        mock_resp.__enter__.return_value = mock_resp
        mock_urlopen.return_value = mock_resp

        resp = self.client.post(
            self.url,
            self._make_payload(
                self.job1, email="human@example.com", turnstile_token="good-token"
            ),
            format="multipart",
            REMOTE_ADDR="203.0.113.42",
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
