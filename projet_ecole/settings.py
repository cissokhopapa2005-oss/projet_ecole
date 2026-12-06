import os
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent

DJANGO_ENV = os.getenv("DJANGO_ENV", "development").strip().lower()
VERCEL_ENV = os.getenv("VERCEL_ENV", "").strip().lower()
IS_PRODUCTION = DJANGO_ENV == "production" or VERCEL_ENV == "production"
IS_VERCEL = os.getenv("VERCEL") == "1" or bool(VERCEL_ENV) or IS_PRODUCTION

DEBUG = (
    not IS_PRODUCTION
    and os.getenv("DJANGO_DEBUG", "False").strip().lower() in {"1", "true", "yes"}
)

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if IS_VERCEL:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY must be configured in the Vercel environment."
        )
    SECRET_KEY = get_random_secret_key()


def _csv_env(name):
    return [
        value.strip()
        for value in os.getenv(name, "").split(",")
        if value.strip()
    ]


OFFICIAL_HOST = "projet-ecole-48t2.vercel.app"
VERCEL_HOSTS = [
    os.getenv(name, "").strip()
    for name in (
        "VERCEL_URL",
        "VERCEL_BRANCH_URL",
        "VERCEL_PROJECT_PRODUCTION_URL",
    )
]
ALLOWED_HOSTS = list(
    dict.fromkeys(
        [
            OFFICIAL_HOST,
            *_csv_env("DJANGO_ALLOWED_HOSTS"),
            *(host for host in VERCEL_HOSTS if host),
        ]
    )
)
if not IS_PRODUCTION:
    ALLOWED_HOSTS.extend(["localhost", "127.0.0.1"])

CSRF_TRUSTED_ORIGINS = list(
    dict.fromkeys(
        [
            f"https://{OFFICIAL_HOST}",
            *(f"https://{host}" for host in VERCEL_HOSTS if host),
            *_csv_env("DJANGO_CSRF_TRUSTED_ORIGINS"),
        ]
    )
)

INSTALLED_APPS = [
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
    'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles',
    'pages', 'students', 'teachers', 'accounts',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware', 'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware', 'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'projet_ecole.urls'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates', 'DIRS': [BASE_DIR / 'templates'], 'APP_DIRS': True, 'OPTIONS': {'context_processors': ['django.template.context_processors.request', 'django.contrib.auth.context_processors.auth', 'django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION = 'projet_ecole.wsgi.application'
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=0,
            ssl_require=True,
        )
    }
elif IS_VERCEL:
    raise ImproperlyConfigured(
        "DATABASE_URL must be configured for Vercel deployments."
    )
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'Africa/Dakar'
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LOGIN_URL = "accounts:login"
