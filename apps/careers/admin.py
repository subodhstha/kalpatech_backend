from django.contrib import admin

from .models import Job, JobApplication


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "department",
        "location",
        "deadline",
        "is_published",
    )

    list_filter = (
        "department",
        "employment_type",
        "is_published",
    )

    search_fields = (
        "title",
        "department",
        "location",
    )

    prepopulated_fields = {
        "slug": ("title",)
    }

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):

    list_display = (
        "full_name",
        "job",
        "email",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "job",
    )

    search_fields = (
        "full_name",
        "email",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    exclude = ("cv",)

    def has_add_permission(self, request):

        return False