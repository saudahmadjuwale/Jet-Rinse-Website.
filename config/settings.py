
import os
from pathlib import Path
from dotenv import load_dotenv


# ==================================================
# 01. PROJECT FOUNDATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# ==================================================
# 02. ENVIRONMENT CONFIGURATION
# ==================================================

IS_RENDER = os.getenv("RENDER", "").lower() == "true"

PREVIEW_MODE = os.getenv(
    "DJANGO_PREVIEW_MODE", "False"
).lower() == "true"

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]

DEBUG = (
    not IS_RENDER
    and os.getenv(
        "DJANGO_DEBUG", "False"
    ).lower() == "true"
)


ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "localhost,127.0.0.1"
    ).split(",")
    if host.strip()
]
ALLOWED_HOSTS.extend([
    "jetandrinse.co.uk",
    "www.jetandrinse.co.uk",
])


RENDER_EXTERNAL_HOSTNAME = os.getenv(
    "RENDER_EXTERNAL_HOSTNAME"
)

if RENDER_EXTERNAL_HOSTNAME:

    ALLOWED_HOSTS.append(
        RENDER_EXTERNAL_HOSTNAME
    )


CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "DJANGO_CSRF_TRUSTED_ORIGINS", ""
    ).split(",")
    if origin.strip()
]
CSRF_TRUSTED_ORIGINS.extend([
    "https://jetandrinse.co.uk",
    "https://www.jetandrinse.co.uk",
])
if RENDER_EXTERNAL_HOSTNAME:

    CSRF_TRUSTED_ORIGINS.append(
        f"https://{RENDER_EXTERNAL_HOSTNAME}"
    )


# ==================================================
# 03. INSTALLED APPLICATIONS
# ==================================================

INSTALLED_APPS = [

    # Django applications

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",

    # Jet & Rinse applications

    "core.apps.CoreConfig",
    "accounts.apps.AccountsConfig",
    "portfolio.apps.PortfolioConfig",
    "media_manager.apps.MediaManagerConfig",
    "enquiries.apps.EnquiriesConfig",
    "dashboard.apps.DashboardConfig",
    "business_settings",

]


# ==================================================
# 04. MIDDLEWARE
# ==================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

if PREVIEW_MODE:
    MIDDLEWARE.insert(
        2,
        "config.middleware.PreviewMiddleware"
    )


# Preview protection

if PREVIEW_MODE:

    MIDDLEWARE.insert(
        1,
        "config.middleware.PreviewMiddleware"
    )


# ==================================================
# 05. URL AND APPLICATION CONFIGURATION
# ==================================================

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"


# ==================================================
# 06. TEMPLATE CONFIGURATION
# ==================================================

TEMPLATES = [

    {
        "BACKEND": (
            "django.template.backends.django.DjangoTemplates"
        ),

        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {

            "context_processors": [

                "django.template.context_processors.request",

                "django.contrib.auth.context_processors.auth",

                "django.contrib.messages.context_processors.messages",

                "core.context_processors.business_details",

                "business_settings.context_processors.business_information",

            ],

        },

    },

]


# ==================================================
# 07. DATABASE
# ==================================================

DATABASES = {

    "default": {

        "ENGINE": "django.db.backends.sqlite3",

        "NAME": BASE_DIR / "db.sqlite3",

        "OPTIONS": {
            "timeout": 20,
        },

    },

}


# ==================================================
# 08. PASSWORD VALIDATION
# ==================================================

AUTH_PASSWORD_VALIDATORS = [

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },

]


# ==================================================
# 09. INTERNATIONALISATION
# ==================================================

LANGUAGE_CODE = "en-gb"

TIME_ZONE = "Europe/London"

USE_I18N = True

USE_TZ = True


# ==================================================
# 10. STATIC FILES
# ==================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"


STORAGES = {

    "default": {

        "BACKEND": (
            "django.core.files.storage.FileSystemStorage"
        ),

    },

    "staticfiles": {

        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedStaticFilesStorage"
        ),

    },

}


# ==================================================
# 11. MEDIA STORAGE
# ==================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media" / "public"

PRIVATE_MEDIA_ROOT = BASE_DIR / "media" / "private"


# ==================================================
# 12. UPLOAD CONFIGURATION
# ==================================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024


# ==================================================
# 13. USER MODEL
# ==================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_USER_MODEL = "accounts.User"


# ==================================================
# 14. AUTHENTICATION
# ==================================================

LOGIN_URL = "/cms/login/"

LOGIN_REDIRECT_URL = "/cms/"

LOGOUT_REDIRECT_URL = "/cms/login/"


# ==================================================
# 15. SECURITY
# ==================================================

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SAMESITE = "Lax"

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"

SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"


# Render HTTPS configuration

if IS_RENDER:

    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https",
    )

    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True


# ==================================================
# 16. EMAIL CONFIGURATION
# ==================================================

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend"
)

DEFAULT_FROM_EMAIL = (
    "Jet & Rinse Website <info@jetandrinse.co.uk>"
)

ENQUIRY_NOTIFICATION_EMAIL = "info@jetandrinse.co.uk"

EMAIL_TIMEOUT = 10


# ==================================================
# 17. CACHE CONFIGURATION
# ==================================================

CACHES = {

    "default": {

        "BACKEND": (
            "django.core.cache.backends.locmem.LocMemCache"
        ),

        "LOCATION": "jet-rinse-cache",

        "TIMEOUT": 300,

        "OPTIONS": {

            "MAX_ENTRIES": 5000,

        },

    },

}
