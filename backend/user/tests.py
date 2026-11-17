from django.urls import reverse
from rest_framework.test import APITestCase

from user.models import User
from user.security.token import token


class UserTestCase(APITestCase):
    def registration_data(self, **overrides):
        data = {
            "username": "reader",
            "name": "Reader",
            "email": "reader@example.com",
            "password": "password123",
        }
        data.update(overrides)
        return data

    def test_regist(self):
        response = self.client.post(
            reverse("regist"),
            self.registration_data(),
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("access_token", body)
        self.assertEqual(body["token_type"], "bearer")
        self.assertIsNotNone(response.cookies.get("token"))

        access = token.decode(body["access_token"], expected_type="access")
        refresh = token.decode(
            response.cookies["token"].value,
            expected_type="refresh",
        )
        self.assertEqual(access["id"], refresh["id"])
        self.assertEqual(User.objects.count(), 1)

    def test_regist_rejects_duplicate_email(self):
        self.client.post(reverse("regist"), self.registration_data())

        response = self.client.post(
            reverse("regist"),
            self.registration_data(username="reader2", email="reader@example.com"),
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.count(), 1)

    def test_regist_rejects_duplicate_username(self):
        self.client.post(reverse("regist"), self.registration_data())

        response = self.client.post(
            reverse("regist"),
            self.registration_data(email="other@example.com"),
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.count(), 1)

    def test_login_by_username_and_email(self):
        user = User.objects.create_user(
            username="reader",
            name="Reader",
            email="reader@example.com",
            password="password123",
        )

        for field in (user.username, user.email):
            response = self.client.post(
                reverse("login"),
                {"field": field, "password": "password123"},
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn("access_token", response.json())
            self.assertIsNotNone(response.cookies.get("token"))

    def test_login_wrong_password(self):
        User.objects.create_user(
            username="reader",
            name="Reader",
            email="reader@example.com",
            password="password123",
        )

        response = self.client.post(
            reverse("login"),
            {"field": "reader", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 401)

    def test_inactive_user_cannot_login(self):
        user = User.objects.create_user(
            username="reader",
            name="Reader",
            email="reader@example.com",
            password="password123",
        )
        user.is_active = False
        user.save(update_fields=["is_active"])

        response = self.client.post(
            reverse("login"),
            {"field": "reader", "password": "password123"},
        )

        self.assertEqual(response.status_code, 401)

    def test_update_token_requires_refresh_cookie(self):
        registration = self.client.post(reverse("regist"), self.registration_data())
        access = registration.json()["access_token"]

        response = self.client.post(
            reverse("update-token"),
            HTTP_AUTHORIZATION=f"Bearer {access}",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access_token", response.json())
        self.assertIsNotNone(response.cookies.get("token"))

    def test_update_token_rejects_access_token_in_cookie(self):
        registration = self.client.post(reverse("regist"), self.registration_data())
        access = registration.json()["access_token"]
        self.client.cookies["token"] = access

        response = self.client.post(reverse("update-token"))

        self.assertEqual(response.status_code, 401)

    def test_refresh_token_cannot_be_used_as_access_token(self):
        registration = self.client.post(reverse("regist"), self.registration_data())
        refresh = registration.cookies["token"].value
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh}")

        response = self.client.get(reverse("me"))

        self.assertEqual(response.status_code, 401)

    def test_get_me(self):
        registration = self.client.post(reverse("regist"), self.registration_data())
        access = registration.json()["access_token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        response = self.client.get(reverse("me"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["username"], "reader")

    def test_inactive_user_cannot_use_access_token(self):
        registration = self.client.post(reverse("regist"), self.registration_data())
        access = registration.json()["access_token"]
        user = User.objects.get(username="reader")
        user.is_active = False
        user.save(update_fields=["is_active"])
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        response = self.client.get(reverse("me"))

        self.assertEqual(response.status_code, 401)
