from django.contrib import admin

from apps.audit.mixins import AuditLogAdminMixin

from .models import Blog, BlogCategory


@admin.register(BlogCategory)
class BlogCategoryAdmin(AuditLogAdminMixin, admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


@admin.register(Blog)
class BlogAdmin(AuditLogAdminMixin, admin.ModelAdmin):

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