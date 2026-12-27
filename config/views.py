from django.conf import settings
from django.shortcuts import render


def root_landing(request):
    """Render the lightweight backend root landing page."""
    context = {
        "environment": "Development" if settings.DEBUG else "Production",
        "api_version": "v1",
    }
    return render(request, "root_landing.html", context)
