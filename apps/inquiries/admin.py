import json

from django import forms
from django.contrib import admin
from unfold.admin import ModelAdmin

from config.admin_mixins import PlaceholderAdminMixin
from .models import Inquiry


class NormalServicesField(forms.CharField):
    """Displays and edits Inquiry.services (JSON list) as normal comma-separated text in Admin."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("required", False)
        kwargs.setdefault(
            "help_text",
            "Separate multiple services with commas (e.g. Web Development, UI/UX Design).",
        )
        kwargs.setdefault("widget", forms.TextInput())
        super().__init__(*args, **kwargs)

    def prepare_value(self, value):
        if value in (None, "", []):
            return ""
        if isinstance(value, str):
            stripped = value.strip()
            if stripped == "[]":
                return ""
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    value = parsed
                else:
                    return value
            except (json.JSONDecodeError, TypeError):
                return value
        if isinstance(value, list):
            return ", ".join(str(item).strip() for item in value if str(item).strip())
        return str(value)

    def to_python(self, value):
        if value in (None, "", []):
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        stripped = str(value).strip()
        if not stripped:
            return []
        if stripped.startswith("[") and stripped.endswith("]"):
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except (json.JSONDecodeError, TypeError):
                pass
        return [part.strip() for part in stripped.split(",") if part.strip()]


@admin.register(Inquiry)
class InquiryAdmin(PlaceholderAdminMixin, ModelAdmin):

    list_display = (
        "name",
        "email",
        "phone_display",
        "services_display",
        "subject",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    list_editable = (
        "status",
    )

    search_fields = (
        "name",
        "email",
        "subject",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Sender Details",
            {
                "fields": ("name", "email", "country_code", "phone"),
            },
        ),
        (
            "Message",
            {
                "fields": ("services", "subject", "message"),
            },
        ),
        (
            "Status & Dates",
            {
                "fields": ("status", "created_at", "updated_at"),
            },
        ),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "services":
            return NormalServicesField(
                label="Services",
                required=not db_field.blank,
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    @admin.display(description="Phone")
    def phone_display(self, obj):
        parts = [p.strip() for p in (obj.country_code or "", obj.phone or "") if p and p.strip()]
        return " ".join(parts) if parts else "-"

    @admin.display(description="Services")
    def services_display(self, obj):
        if isinstance(obj.services, list) and obj.services:
            return ", ".join(str(s) for s in obj.services)
        return "-"
