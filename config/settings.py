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

DEBUG = os.getenv("DEBUG", "False") == "True"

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
    'apps.audit.middleware.AuditRequestMiddleware',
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
STATIC_ROOT = BASE_DIR / "staticfiles"


# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

EMAIL_BACKEND = os.getenv(
    "EMAIL_BACKEND",
    "django.core.mail.backends.smtp.EmailBackend",
)
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "True") == "True"
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "False") == "True"
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "").strip()
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "").strip()
EMAIL_TIMEOUT = int(os.getenv("EMAIL_TIMEOUT", "10"))
DEFAULT_FROM_EMAIL = os.getenv(
    "DEFAULT_FROM_EMAIL",
    f"Kalpa Tech <{EMAIL_HOST_USER}>" if EMAIL_HOST_USER else "Kalpa Tech <noreply@kalpatech.com>",
).strip()
COMPANY_NOTIFICATION_EMAIL = os.getenv(
    "COMPANY_NOTIFICATION_EMAIL",
    "cucuyf01@gmail.com",
).strip()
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
    "django_ckeditor_5",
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
            "http://localhost:3001",
            "http://127.0.0.1:3001",
        ]
        if origin.strip()
    )
)
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAdminUser",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "shared.exceptions.custom_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "60/minute",
        "user": "300/minute",
        "job_application": os.getenv("JOB_APPLICATION_THROTTLE_RATE", "5/hour"),
        "email_submission": os.getenv("EMAIL_SUBMISSION_THROTTLE_RATE", "3/hour"),
        "inquiry": "10/hour",
    },
    "DEFAULT_RENDERER_CLASSES": (
        [
            "rest_framework.renderers.JSONRenderer",
            "rest_framework.renderers.BrowsableAPIRenderer",
        ]
        if DEBUG
        else [
            "rest_framework.renderers.JSONRenderer",
        ]
    ),
}

REDIS_URL = os.getenv("REDIS_URL", "")
if REDIS_URL:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": REDIS_URL,
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        }
    }

TRUSTED_PROXIES = [
    ip.strip()
    for ip in os.getenv("TRUSTED_PROXIES", "").split(",")
    if ip.strip()
]

TURNSTILE_SECRET_KEY = os.getenv("TURNSTILE_SECRET_KEY", "")
TURNSTILE_VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"

CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS
CORS_ALLOW_CREDENTIALS = True

X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 3600
CSRF_COOKIE_HTTPONLY = True

if not DEBUG:
    SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "True") == "False"
    if SECURE_SSL_REDIRECT:
        SESSION_COOKIE_SECURE = True
        CSRF_COOKIE_SECURE = True
        SECURE_HSTS_SECONDS = 31536000
        SECURE_HSTS_INCLUDE_SUBDOMAINS = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "[%(asctime)s] %(levelname)s %(name)s: %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        },
    },
    "loggers": {
        "app": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "security": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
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

CKEDITOR_5_FILE_UPLOAD_PERMISSION = "staff"
CKEDITOR_5_UPLOAD_PATH = "uploads/ckeditor5/"
CKEDITOR_5_CUSTOM_CSS = "admin/css/custom_unfold.css"

_CKEDITOR_5_TOOLBAR = [
    "heading",
    "|",
    "bold",
    "italic",
    "underline",
    "|",
    "fontFamily",
    "fontSize",
    "fontColor",
    "fontBackgroundColor",
    "|",
    "alignment",
    "bulletedList",
    "numberedList",
    "|",
    "link",
    "blockQuote",
    "insertTable",
    "imageUpload",
    "|",
    "undo",
    "redo",
]

_CKEDITOR_5_BASE_CONFIG = {
    "toolbar": {
        "items": _CKEDITOR_5_TOOLBAR,
        "shouldNotGroupWhenFull": True,
    },
    "heading": {
        "options": [
            {"model": "paragraph", "title": "Paragraph", "class": "ck-heading_paragraph"},
            {"model": "heading1", "view": "h1", "title": "Heading 1", "class": "ck-heading_heading1"},
            {"model": "heading2", "view": "h2", "title": "Heading 2", "class": "ck-heading_heading2"},
            {"model": "heading3", "view": "h3", "title": "Heading 3", "class": "ck-heading_heading3"},
            {"model": "heading4", "view": "h4", "title": "Heading 4", "class": "ck-heading_heading4"},
        ]
    },
    "fontFamily": {
        "supportAllValues": True,
    },
    "fontSize": {
        "options": [10, 12, 14, "default", 18, 20, 24, 28, 32],
        "supportAllValues": True,
    },
    "image": {
        "toolbar": [
            "imageTextAlternative",
            "|",
            "imageStyle:alignLeft",
            "imageStyle:alignRight",
            "imageStyle:alignCenter",
            "imageStyle:side",
        ],
    },
    "table": {
        "contentToolbar": [
            "tableColumn",
            "tableRow",
            "mergeTableCells",
            "tableProperties",
            "tableCellProperties",
        ],
    },
}

CKEDITOR_5_CONFIGS = {
    "default": _CKEDITOR_5_BASE_CONFIG,
    "extends": _CKEDITOR_5_BASE_CONFIG,
}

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
                        "title": "Roles & Permissions",
                        "icon": "admin_panel_settings",
                        "link": "/admin/auth/group/",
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



CELERY_BROKER_URL = env(
    "REDIS_URL",
    default="redis://localhost:6379/0"
)


CELERY_RESULT_BACKEND = env(
    "CELERY_RESULT_BACKEND",
    default="redis://localhost:6379/1"
)

CELERY_TASK_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_RESULT_SERIALIZER = "json"

CELERY_TIMEZONE = "Asia/Kathmandu"
CELERY_ENABLE_UTC = True

CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 300
CELERY_TASK_SOFT_TIME_LIMIT = 240