from django.db import models

from user.models import User


class Book(models.Model):
    name = models.CharField(max_length=50, db_index=True)
    description = models.CharField(max_length=500, null=True)
    author = models.CharField(max_length=100, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pub_date = models.DateTimeField(auto_now=True)
    create_at = models.DateTimeField(auto_now_add=True, db_index=True)
    photo = models.ImageField(upload_to="books", null=True)
    document = models.FileField(upload_to="books", null=True)
    count_favorites = models.IntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["-create_at"]

    def __str__(self) -> str:
        return self.name
