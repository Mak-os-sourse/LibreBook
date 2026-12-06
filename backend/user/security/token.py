import jwt
import time
from typing import Any

from settings import settings

class Token:
    def create_tokens(self, id: int,  username: str, email: str) -> tuple[str, str]:
        """Use access, refresh = token.create(...)"""
        now = int(time.time())
        refresh_exp = now + settings.jwt_refresh_exp
        access_exp = now + settings.jwt_access_exp
        
        refresh = self.encode(id, username, email, exp=refresh_exp, token_type="refresh")
        access = self.encode(id, username, email, exp=access_exp)
        return access, refresh
    
    def encode(self, id: int, username: str, email: str, exp: int, token_type: str = "access") -> str:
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
    
    def decode(self, token: str, verify_exp: bool = True, expected_type: str | None = None) -> dict[Any, Any]:
        data = jwt.decode(
            token,
            key=settings.jwt_key,
            algorithms=settings.jwt_algorithm,
            options={"verify_exp": verify_exp}
        )
        if expected_type is not None and data.get("type") != expected_type:
            raise jwt.InvalidTokenError("Wrong token type")
        return data
        
token = Token()