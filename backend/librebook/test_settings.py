import os
import tempfile

os.environ.setdefault("JWT_KEY", "test-jwt-key-0123456789abcdef0123456789")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("DJANGO_SECRET_KEY", "test-django-key")

from .settings import *  # noqa: E402,F401,F403


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

MEDIA_ROOT = tempfile.mkdtemp(prefix="librebook-test-media-")
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]
