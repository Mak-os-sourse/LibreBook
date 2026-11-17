from django.db import models

from book.models import Book
from user.models import User


class Favorites(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    create_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-create_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "book"], name="uniq_field"),
        ]

    def __str__(self) -> str:
        return f"{self.user} -> {self.book}"
