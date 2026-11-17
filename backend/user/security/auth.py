import jwt
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request

from user.models import User
from user.security.token import token


def authenticate(request, field: str, password: str):
    data = {"email": field} if "@" in field else {"username": field}
    try:
        user = User.objects.get(**data)
    except User.DoesNotExist:
        return None

    if user.check_password(password) and user.is_active:
        return user
    return None


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request: Request):
        data = request.headers.get("Authorization")
        if data is None:
            return None
        if not data.startswith("Bearer "):
            raise AuthenticationFailed("Bearer token expected")

        try:
            access_data = token.decode(
                data.removeprefix("Bearer "),
                expected_type="access",
            )
            user = User.objects.get(id=access_data["id"])
        except (jwt.PyJWTError, KeyError, User.DoesNotExist):
            raise AuthenticationFailed("Could not validate token")

        if not user.is_active:
            raise AuthenticationFailed("User is inactive")

        request.user = user
        return user, access_data

    def authenticate_header(self, request: Request) -> str:
        return "Bearer"
