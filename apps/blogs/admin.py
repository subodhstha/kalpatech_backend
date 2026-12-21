from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin

from apps.audit.mixins import AuditLogAdminMixin

from .models import Blog, BlogCategory


@admin.register(BlogCategory)
class BlogCategoryAdmin(PlaceholderAdminMixin, AuditLogAdminMixin, ModelAdmin):

    list_display = (
        "id",
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


@admin.register(Blog)
class BlogAdmin(PlaceholderAdminMixin, AuditLogAdminMixin, ModelAdmin):

    list_display = (
        "title",
        "category",
        "author",
        "is_published",
        "created_at",
    )

    list_filter = (
        "category",
        "is_published",
    )

    search_fields = (
        "title",
        "author",
        "description",
    )

    prepopulated_fields = {
        "slug": ("title",)
    }

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Article Details",
            {
                "description": "Main title, category, and author shown on the website.",
                "fields": (
                    "title",
                    "detail_title",
                    "highlight_word",
                    "slug",
                    "category",
                    "author",
                    "author_role",
                    "read_time",
                ),
            },
        ),
        (
            "Content & Media",
            {
                "description": "Write the blog post content and upload a cover image.",
                "fields": ("description", "content", "sections", "image"),
            },
        ),
        (
            "Publishing & Timestamps",
            {
                "fields": ("is_published", "created_at", "updated_at"),
            },
        ),
    )