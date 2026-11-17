import time
from typing import Any

import jwt

from settings import settings


class Token:
    def create_tokens(self, id: int, username: str, email: str) -> tuple[str, str]:
        now = int(time.time())
        access = self.encode(
            id,
            username,
            email,
            exp=now + settings.jwt_access_exp,
            token_type="access",
        )
        refresh = self.encode(
            id,
            username,
            email,
            exp=now + settings.jwt_refresh_exp,
            token_type="refresh",
        )
        return access, refresh

    def encode(
        self,
        id: int,
        username: str,
        email: str,
        exp: int,
        token_type: str,
    ) -> str:
        return jwt.encode(
            {
                "id": id,
                "username": username,
                "email": email,
                "type": token_type,
                "exp": exp,
            },
            key=settings.jwt_key,
            algorithm=settings.jwt_algorithm,
        )

    def decode(
        self,
        token: str,
        expected_type: str | None = None,
        verify_exp: bool = True,
    ) -> dict[Any, Any]:
        data = jwt.decode(
            token,
            key=settings.jwt_key,
            algorithms=[settings.jwt_algorithm],
            options={"verify_exp": verify_exp},
        )
        if expected_type is not None and data.get("type") != expected_type:
            raise jwt.InvalidTokenError("Invalid token type")
        return data


token = Token()
