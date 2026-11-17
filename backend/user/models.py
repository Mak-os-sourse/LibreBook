from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    create_at = models.DateTimeField(auto_now_add=True)

    last_login = None
    first_name = None
    last_name = None
    date_joined = None

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return self.username
