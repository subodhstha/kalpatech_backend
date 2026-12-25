from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Job, JobApplication


VALID_PDF_BYTES = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"
TWENTY_FIVE_WORDS = " ".join(["experience"] * 25)


class JobApplicationValidationTests(APITestCase):
    def setUp(self):
        self.url = reverse("job-application-create")
        self.active_job = Job.objects.create(
            title="Backend Engineer",
            slug="backend-engineer",
            department="Engineering",
            location="Kathmandu",
            employment_type="Full-time",
            deadline=timezone.localdate() + timedelta(days=10),
            description="Build APIs",
            requirements="Python",
            responsibilities="Code",
            is_published=True,
        )
        self.expired_job = Job.objects.create(
            title="Expired Role",
            slug="expired-role",
            department="Engineering",
            location="Kathmandu",
            employment_type="Full-time",
            deadline=timezone.localdate() - timedelta(days=1),
            description="Old",
            requirements="Python",
            responsibilities="Code",
            is_published=True,
        )

    def _valid_payload(self, **overrides):
        cv = overrides.pop(
            "cv",
            SimpleUploadedFile("resume.pdf", VALID_PDF_BYTES, content_type="application/pdf"),
        )
        data = {
            "job": self.active_job.id,
            "full_name": "Aarav Shrestha",
            "email": "aarav@example.com",
            "country_code": "+977",
            "phone": "9800000000",
            "location": "Kathmandu, Nepal",
            "education_level": "Bachelor's",
            "college": "Tribhuvan University",
            "field_of_study": "Computer Science",
            "graduation_year": "2024",
            "years_of_experience": "2 years",
            "employment_status": "Employed",
            "organization": "Tech Corp",
            "technologies": "Python, Django, TypeScript",
            "portfolio_url": "https://example.com",
            "github_url": "https://github.com/example",
            "featured_project": "Built a scalable API",
            "why_join": TWENTY_FIVE_WORDS,
            "about_yourself": TWENTY_FIVE_WORDS,
            "hope_to_learn": TWENTY_FIVE_WORDS,
            "cover_letter": "Cover letter text",
            "confirm_accurate": True,
            "confirm_privacy": True,
            "cv": cv,
        }
        data.update(overrides)
        return data

    def test_valid_application_succeeds(self):
        response = self.client.post(self.url, self._valid_payload(), format="multipart")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(JobApplication.objects.count(), 1)

    def test_rejects_invalid_full_name_with_numbers_or_html(self):
        for bad_name in ("Aarav123", "<script>alert(1)</script>", "Aarav 😀"):
            response = self.client.post(
                self.url, self._valid_payload(full_name=bad_name), format="multipart"
            )
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("full_name", response.data)

    def test_rejects_non_10_digit_phone(self):
        for bad_phone in ("980000000", "98000000001", "+9779800000000", "98000abcde"):
            response = self.client.post(
                self.url, self._valid_payload(phone=bad_phone), format="multipart"
            )
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("phone", response.data)

    def test_rejects_invalid_graduation_year(self):
        for bad_year in ("202", "abcd", "1900"):
            response = self.client.post(
                self.url, self._valid_payload(graduation_year=bad_year), format="multipart"
            )
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("graduation_year", response.data)

    def test_rejects_short_written_response(self):
        response = self.client.post(
            self.url, self._valid_payload(why_join="Too short"), format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("why_join", response.data)

    def test_rejects_renamed_or_corrupted_pdf(self):
        fake_pdf = SimpleUploadedFile(
            "malware.pdf", b"MZ\x90\x00not a pdf", content_type="application/pdf"
        )
        response = self.client.post(
            self.url, self._valid_payload(cv=fake_pdf), format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cv", response.data)

        corrupted_pdf = SimpleUploadedFile(
            "corrupt.pdf", b"%PDF-1.4\ntruncated without eof", content_type="application/pdf"
        )
        response = self.client.post(
            self.url, self._valid_payload(cv=corrupted_pdf), format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("cv", response.data)

    def test_rejects_expired_job(self):
        response = self.client.post(
            self.url, self._valid_payload(job=self.expired_job.id), format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("job", response.data)

    def test_rejects_unchecked_confirmations(self):
        response = self.client.post(
            self.url, self._valid_payload(confirm_accurate=False), format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("confirm_accurate", response.data)
