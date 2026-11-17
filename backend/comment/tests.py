from django.urls import reverse
from rest_framework.test import APITestCase

from book.models import Book
from comment.models import Comment
from user.models import User


class CommentTestCase(APITestCase):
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

    def test_create_and_list(self):
        self.client.force_authenticate(self.user)

        response = self.client.post(
            reverse("comment-list"),
            {"book": self.book.id, "content": "A good book"},
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["user"]["username"], "reader")
        self.assertEqual(Comment.objects.count(), 1)

        list_response = self.client.get(
            reverse("comment-list"),
            {"book": self.book.id},
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(list_response.json()["count"], 1)

    def test_delete_only_own_comment(self):
        other = User.objects.create_user(
            username="other",
            name="Other reader",
            email="other@example.com",
            password="password123",
        )
        comment = Comment.objects.create(
            content="A comment",
            user=other,
            book=self.book,
        )
        self.client.force_authenticate(self.user)

        response = self.client.delete(
            reverse("comment-detail", args=[comment.id])
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Comment.objects.filter(id=comment.id).exists())

    def test_anonymous_can_read_but_not_write(self):
        Comment.objects.create(content="A comment", user=self.user, book=self.book)

        list_response = self.client.get(
            reverse("comment-list"),
            {"book": self.book.id},
        )
        create_response = self.client.post(
            reverse("comment-list"),
            {"book": self.book.id, "content": "New comment"},
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(create_response.status_code, 401)
