from apps.blogs.models import Blog
from apps.careers.models import Job, JobApplication
from apps.inquiries.models import Inquiry
from apps.projects.models import Project
from apps.services.models import Service


def dashboard_callback(request, context):
    """Provide plain-English metrics and recent activity for the admin home page."""
    total_inquiries = Inquiry.objects.count()
    published_services = Service.objects.filter(is_published=True).count()
    published_projects = Project.objects.filter(is_published=True).count()
    open_jobs = Job.objects.filter(is_published=True).count()
    total_blogs = Blog.objects.filter(is_published=True).count()
    total_applications = JobApplication.objects.count()

    recent_inquiries = Inquiry.objects.order_by("-created_at")[:5]

    context.update(
        {
            "kpi_cards": [
                {
                    "title": "Customer Inquiries",
                    "value": total_inquiries,
                    "subtitle": "Messages from website visitors",
                    "icon": "mail",
                    "link": "/admin/inquiries/inquiry/",
                },
                {
                    "title": "Published Services",
                    "value": published_services,
                    "subtitle": "Services visible on website",
                    "icon": "design_services",
                    "link": "/admin/services/service/",
                },
                {
                    "title": "Published Projects",
                    "value": published_projects,
                    "subtitle": "Portfolio items shown",
                    "icon": "work",
                    "link": "/admin/projects/project/",
                },
                {
                    "title": "Open Job Positions",
                    "value": open_jobs,
                    "subtitle": f"{total_applications} total applications",
                    "icon": "business_center",
                    "link": "/admin/careers/job/",
                },
            ],
            "quick_actions": [
                {
                    "title": "View Inquiries",
                    "icon": "mail",
                    "link": "/admin/inquiries/inquiry/",
                },
                {
                    "title": "Write Blog Post",
                    "icon": "edit_note",
                    "link": "/admin/blogs/blog/add/",
                },
                {
                    "title": "Add New Project",
                    "icon": "add_business",
                    "link": "/admin/projects/project/add/",
                },
                {
                    "title": "Add New Service",
                    "icon": "add_circle",
                    "link": "/admin/services/service/add/",
                },
                {
                    "title": "Upload Gallery Photo",
                    "icon": "add_photo_alternate",
                    "link": "/admin/gallery/galleryimage/add/",
                },
            ],
            "total_blogs": total_blogs,
            "recent_inquiries": recent_inquiries,
        }
    )
    return context
