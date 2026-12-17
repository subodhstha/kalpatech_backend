from django import forms


class PlaceholderAdminMixin:
    """Automatically adds clear placeholder text to form inputs based on field labels."""

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        for field_name, field in form.base_fields.items():
            widget = field.widget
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
