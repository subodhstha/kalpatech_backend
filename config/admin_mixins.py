import json

from django import forms
from django.db import models
from django_ckeditor_5.fields import CKEditor5Field
from django_ckeditor_5.widgets import CKEditor5Widget


class PlaceholderAdminMixin:
    """Automatically adds clear placeholder text to form inputs based on field labels."""

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        for field_name, field in form.base_fields.items():
            widget = field.widget
            if isinstance(widget, CKEditor5Widget):
                continue
            if isinstance(
                widget,
                (
                    forms.TextInput,
                    forms.EmailInput,
                    forms.URLInput,
                    forms.NumberInput,
                    forms.Textarea,
                ),
            ) and not widget.attrs.get("placeholder"):
                label = field.label or field_name.replace("_", " ").title()
                widget.attrs["placeholder"] = f"Enter {label.lower()}..."
        return form


class CKEditor5JSONListField(forms.CharField):
    """Form field that edits JSONField(default=list) content with CKEditor 5 while storing a JSON list."""

    def __init__(self, *args, config_name="extends", **kwargs):
        kwargs.setdefault("required", False)
        kwargs.setdefault("widget", CKEditor5Widget(config_name=config_name))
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
            if not value:
                return ""
            if all(isinstance(item, str) for item in value):
                return "\n".join(value)
            return json.dumps(value, indent=2, ensure_ascii=False)
        return str(value)

    def to_python(self, value):
        if value in (None, "", []):
            return []
        if isinstance(value, list):
            return value
        if not isinstance(value, str):
            return [str(value)]
        if CKEditor5Field._is_empty_html(value):
            return []
        stripped = value.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, TypeError):
                pass
        return [value]


class RichTextJSONAdminMixin:
    """Renders JSONField(default=list) content fields using CKEditor 5 in Django Admin."""

    rich_text_json_fields: tuple[str, ...] = ()

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if isinstance(db_field, models.JSONField) and (
            not self.rich_text_json_fields or db_field.name in self.rich_text_json_fields
        ):
            return CKEditor5JSONListField(
                label=db_field.verbose_name.capitalize() if db_field.verbose_name else None,
                help_text=db_field.help_text,
                required=not db_field.blank,
            )
        return super().formfield_for_dbfield(db_field, request, **kwargs)
