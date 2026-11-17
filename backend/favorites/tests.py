from django.urls import reverse
from rest_framework.test import APITestCase

from book.models import Book
from favorites.models import Favorites
from user.models import User


class FavoritesMixinTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="reader",
            name="Reader",
            email="reader@example.com",
            password="password123",
        )
        self.book = Book.objects.create(
            name="Test book",
            description="Description",
            author="Author",
            user=self.user,
        )
        self.client.force_authenticate(self.user)

    def test_create_and_delete(self):
        response = self.client.post(
            reverse("favorites-list"),
            {"book": self.book.id},
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(Favorites.objects.filter(id=response.json()["id"]).exists())
        self.book.refresh_from_db()
        self.assertEqual(self.book.count_favorites, 1)

        delete_response = self.client.delete(
            reverse("favorites-detail", args=[response.json()["id"]])
        )

        self.assertEqual(delete_response.status_code, 204)
        self.book.refresh_from_db()
        self.assertEqual(self.book.count_favorites, 0)

    def test_duplicate_favorite_rejected(self):
        self.client.post(reverse("favorites-list"), {"book": self.book.id})
        response = self.client.post(
            reverse("favorites-list"),
            {"book": self.book.id},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Favorites.objects.count(), 1)
        self.book.refresh_from_db()
        self.assertEqual(self.book.count_favorites, 1)

    def test_list_returns_only_current_user_favorites(self):
        other = User.objects.create_user(
            username="other",
            name="Other reader",
            email="other@example.com",
            password="password123",
        )
        other_book = Book.objects.create(
            name="Another book",
            description="Description",
            author="Author",
            user=other,
        )
        Favorites.objects.create(user=other, book=other_book)
        Favorites.objects.create(user=self.user, book=self.book)

        response = self.client.get(reverse("favorites-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["results"][0]["book"]["id"], self.book.id)

    def test_requires_authentication(self):
        self.client.force_authenticate(None)

        response = self.client.get(reverse("favorites-list"))

        self.assertEqual(response.status_code, 401)
