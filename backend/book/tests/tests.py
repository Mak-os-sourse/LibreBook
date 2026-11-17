from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from book.models import Book
from book.utils import add_book
from user.utils import add_user

TEST_IMAGE = Path(__file__).resolve().parent / "test.jpeg"


@override_settings(MEDIA_ROOT=TEST_IMAGE.parent / "media")
class BookTestCase(APITestCase):
    def test_upload_file(self):
        book = add_book()
        self.client.force_authenticate(book.user)

        with TEST_IMAGE.open("rb") as image:
            response = self.client.post(
                reverse("update-book-image"),
                {"file": image, "book_id": book.id},
                format="multipart",
            )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

    def test_upload_file_error(self):
        book = add_book()
        self.client.force_authenticate(book.user)
        file = SimpleUploadedFile(
            "test.jpeg",
            b"Hello world!",
            content_type="image/jpeg",
        )

        response = self.client.post(
            reverse("update-book-image"),
            {"file": file, "book_id": book.id},
            format="multipart",
        )

        self.assertEqual(response.status_code, 415)

    def test_upload_other_user_book_forbidden(self):
        book = add_book()
        other = add_user()
        self.client.force_authenticate(other)

        with TEST_IMAGE.open("rb") as image:
            response = self.client.post(
                reverse("update-book-image"),
                {"file": image, "book_id": book.id},
                format="multipart",
            )

        self.assertEqual(response.status_code, 403)

    def test_book_list_is_paginated_and_has_no_n_plus_one(self):
        user = add_user()
        Book.objects.bulk_create(
            [
                Book(
                    name=f"Book number {index}",
                    description="Description",
                    author="Author",
                    user=user,
                )
                for index in range(30)
            ]
        )

        response = self.client.get(reverse("book-list"))
        data = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["count"], 30)
        self.assertEqual(len(data["results"]), 24)
        self.assertIsNotNone(data["next"])

    def test_book_list_uses_join_for_user(self):
        user = add_user()
        Book.objects.bulk_create(
            [
                Book(
                    name=f"Book number {index}",
                    description="Description",
                    author="Author",
                    user=user,
                )
                for index in range(10)
            ]
        )

        with self.assertNumQueries(2):
            response = self.client.get(reverse("book-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["results"]), 10)

    def test_book_create_assigns_request_user(self):
        user = add_user()
        self.client.force_authenticate(user)

        response = self.client.post(
            reverse("book-list"),
            {
                "name": "New book",
                "description": "Description",
                "author": "Author",
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Book.objects.get(id=response.json()["id"]).user_id, user.id)

    def test_book_update_other_user_forbidden(self):
        book = add_book()
        other = add_user()
        self.client.force_authenticate(other)

        response = self.client.patch(
            reverse("book-detail", args=[book.id]),
            {"name": "Someone else's change"},
        )

        self.assertEqual(response.status_code, 403)
