from django.apps import AppConfig


class AuditConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.audit"

    def ready(self):
        from . import signals  # noqa: F401
        from auditlog.registry import auditlog
        from django.contrib.auth import get_user_model

        from apps.blogs.models import Blog, BlogCategory
        from apps.careers.models import Job, JobApplication
        from apps.gallery.models import GalleryImage
        from apps.inquiries.models import Inquiry
        from apps.projects.models import Project
        from apps.services.models import Service, ServiceCategory
        from apps.team.models import TeamMember
        from apps.testimonials.models import Testimonial

        auditlog.register(get_user_model(), exclude_fields=["password"])
        for model in (
            Blog,
            BlogCategory,
            Job,
            JobApplication,
            GalleryImage,
            Inquiry,
            Project,
            Service,
            ServiceCategory,
            TeamMember,
            Testimonial,
        ):
            auditlog.register(model)
