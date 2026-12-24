"""
Django settings for health_management project.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(key, default=False):
    """从环境变量解析布尔值，未设置时返回 default。"""
    value = os.environ.get(key)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


# 密钥与运行模式由环境变量控制；开发/演示时提供可直接运行的默认值。
# 生产部署请设置 DJANGO_SECRET_KEY、DJANGO_DEBUG=False、DJANGO_ALLOWED_HOSTS。
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-i%6$!h1n0w0aa)iy8f43xbla-xqv@^ds9bbyqqbs!@q&5b9p3n",
)
DEBUG = _env_bool("DJANGO_DEBUG", default=True)
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "*").split(",")
    if host.strip()
]

# 关闭 DEBUG（生产模式）时，禁止使用内置开发密钥和通配主机，避免裸奔上线。
if not DEBUG:
    if SECRET_KEY.startswith("django-insecure-"):
        raise RuntimeError("生产环境必须通过环境变量 DJANGO_SECRET_KEY 设置安全密钥")
    if "*" in ALLOWED_HOSTS:
        raise RuntimeError("生产环境必须通过环境变量 DJANGO_ALLOWED_HOSTS 指定允许的域名")

# YOLO 模型路径：基于项目根目录配置，支持环境变量覆盖，避免硬编码绝对路径。
YOLO_VEGETABLE_MODEL_PATH = Path(
    os.environ.get(
        "YOLO_VEGETABLE_MODEL_PATH",
        BASE_DIR / "runs" / "vegetable_train_v2" / "weights" / "last.pt",
    )
)
YOLO_FRUIT_MODEL_PATH = Path(
    os.environ.get(
        "YOLO_FRUIT_MODEL_PATH",
        BASE_DIR / "runs" / "fruit_train" / "weights" / "best.pt",
    )
)

# 生产模式下自动启用 HTTPS 相关的安全 Cookie / HSTS 配置
if not DEBUG:
    SECURE_SSL_REDIRECT = _env_bool("SECURE_SSL_REDIRECT", default=True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "health_management.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "health_management.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
