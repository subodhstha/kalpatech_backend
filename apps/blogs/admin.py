from django.contrib import admin
from unfold.admin import ModelAdmin
from unfold.widgets import UnfoldAdminDateWidget

from config.admin_mixins import PlaceholderAdminMixin, RichTextJSONAdminMixin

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
class BlogAdmin(PlaceholderAdminMixin, RichTextJSONAdminMixin, AuditLogAdminMixin, ModelAdmin):
    rich_text_json_fields = ("sections",)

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

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "read_time":
            kwargs["widget"] = UnfoldAdminDateWidget()
        return super().formfield_for_dbfield(db_field, request, **kwargs)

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