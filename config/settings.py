from pathlib import Path
import os
from dotenv import load_dotenv

import environ
import dj_database_url

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False)
)

environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "django-insecure-r8#uh7xj#tug55n6k3y(uj#-sk8+hp3enttce9*qm4ov55#ll2",
)

DEBUG = os.getenv("DEBUG", "True") == "True"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'auditlog.middleware.AuditlogMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'


# Database
#https://docs.djangoproject.com/en/6.1/ref/settings/#databases

# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.sqlite3',
#         'NAME': BASE_DIR / 'db.sqlite3',
#     }
# }

DATABASES = {
    "default": dj_database_url.config(
        default=env("DATABASE_URL"),
        conn_max_age=600,
        ssl_require=True,
    )
}

# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]



# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = 'static/'


# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}
INSTALLED_APPS = [
    # Unfold Admin UI (must be before django.contrib.admin)
    "unfold",

    # Django default applications
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Third-party applications
    "auditlog",
    "rest_framework",
    "corsheaders",
    "drf_spectacular",

    # Project applications
    "apps.accounts",
    "apps.audit",
    "apps.services",
    "apps.projects",
    "apps.blogs",
    "apps.careers",
    "apps.inquiries",
    "apps.testimonials",
    "apps.team",
    "apps.gallery",
]
MIDDLEWARE.insert(
    1,
    "corsheaders.middleware.CorsMiddleware"
)
_frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000").strip()
CORS_ALLOWED_ORIGINS = list(
    dict.fromkeys(
        origin.strip()
        for origin in [
            _frontend_url,
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
        if origin.strip()
    )
)
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAdminUser",
    ],
    "DEFAULT_SCHEMA_CLASS":
        "drf_spectacular.openapi.AutoSchema",
}
if os.getenv("DB_ENGINE") == "postgresql":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["DB_NAME"],
            "USER": os.environ["DB_USER"],
            "PASSWORD": os.environ["DB_PASSWORD"],
            "HOST": os.getenv("DB_HOST", "localhost"),
            "PORT": os.getenv("DB_PORT", "5432"),
        }
    }
TIME_ZONE = "Asia/Kathmandu"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

UNFOLD = {
    "SITE_TITLE": "Kalpa Tech Control Panel",
    "SITE_HEADER": "Kalpa Tech",
    "SITE_SUBHEADER": "Website & Business Management",
    "SITE_SYMBOL": "dashboard",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": False,
    "BORDER_RADIUS": "8px",
    "STYLES": [
        lambda request: "/static/admin/css/custom_unfold.css",
    ],
    "COLORS": {
        "primary": {
            "50": "239 246 255",
            "100": "219 234 254",
            "200": "191 219 254",
            "300": "147 197 253",
            "400": "96 165 250",
            "500": "59 130 246",
            "600": "37 99 235",
            "700": "29 78 216",
            "800": "30 64 175",
            "900": "30 58 138",
            "950": "23 37 84",
        },
    },
    "DASHBOARD_CALLBACK": "config.dashboard.dashboard_callback",
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Home",
                "separator": False,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": "/admin/",
                    },
                ],
            },
            {
                "title": "Customer Inquiries",
                "separator": True,
                "items": [
                    {
                        "title": "All Inquiries",
                        "icon": "mail",
                        "link": "/admin/inquiries/inquiry/",
                    },
                ],
            },
            {
                "title": "Website Content",
                "separator": True,
                "items": [
                    {
                        "title": "Service Categories",
                        "icon": "category",
                        "link": "/admin/services/servicecategory/",
                    },
                    {
                        "title": "Services",
                        "icon": "design_services",
                        "link": "/admin/services/service/",
                    },
                    {
                        "title": "Projects & Portfolio",
                        "icon": "work",
                        "link": "/admin/projects/project/",
                    },
                    {
                        "title": "Blog Categories",
                        "icon": "label",
                        "link": "/admin/blogs/blogcategory/",
                    },
                    {
                        "title": "Blog Posts",
                        "icon": "article",
                        "link": "/admin/blogs/blog/",
                    },
                    {
                        "title": "Photo Gallery",
                        "icon": "photo_library",
                        "link": "/admin/gallery/galleryimage/",
                    },
                    {
                        "title": "Client Testimonials",
                        "icon": "format_quote",
                        "link": "/admin/testimonials/testimonial/",
                    },
                ],
            },
            {
                "title": "Company & Hiring",
                "separator": True,
                "items": [
                    {
                        "title": "Team Members",
                        "icon": "badge",
                        "link": "/admin/team/teammember/",
                    },
                    {
                        "title": "Job Openings",
                        "icon": "business_center",
                        "link": "/admin/careers/job/",
                    },
                    {
                        "title": "Job Applications",
                        "icon": "assignment_ind",
                        "link": "/admin/careers/jobapplication/",
                    },
                ],
            },
            {
                "title": "Settings & Activity",
                "separator": True,
                "items": [
                    {
                        "title": "Staff Accounts",
                        "icon": "group",
                        "link": "/admin/auth/user/",
                    },
                    {
                        "title": "Activity History",
                        "icon": "history",
                        "link": "/admin/audit/auditlog/",
                    },
                ],
            },
        ],
    },
}