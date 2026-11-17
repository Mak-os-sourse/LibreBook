import jwt
from django.db import IntegrityError, transaction
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, mixins, status, viewsets
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response

from settings import settings
from user.models import User
from user.security import IsOwnerOrReadOnly, authenticate, token
from user.serializers import LoginUser, RegistUser, TokenResponse, UserSerializer


def _token_response(access_token: str, refresh_token: str) -> Response:
    response = Response(
        TokenResponse(
            {
                "access_token": access_token,
                "expires_in": settings.jwt_access_exp,
            }
        ).data
    )
    response.set_cookie(
        "token",
        refresh_token,
        httponly=True,
        secure=settings.jwt_cookie_secure,
    )
    return response


@extend_schema(request=None, responses=TokenResponse)
@api_view(["POST"])
@authentication_classes([])
def update_token(request: Request):
    refresh_token = request.COOKIES.get("token")
    if refresh_token is None:
        return Response(status=status.HTTP_401_UNAUTHORIZED)

    try:
        data = token.decode(refresh_token, expected_type="refresh")
    except jwt.PyJWTError:
        return Response(status=status.HTTP_401_UNAUTHORIZED)

    access, refresh = token.create_tokens(
        id=data["id"],
        username=data["username"],
        email=data["email"],
    )
    return _token_response(access, refresh)


@extend_schema(request=RegistUser, responses=TokenResponse)
@api_view(["POST"])
@authentication_classes([])
def regist(request: Request):
    data = RegistUser(data=request.data)
    data.is_valid(raise_exception=True)

    username = data.validated_data["username"]
    email = data.validated_data["email"]
    if (
        User.objects.filter(username=username).exists()
        or User.objects.filter(email=email).exists()
    ):
        return Response(
            {"detail": "A user with this username or email already exists."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = User(**data.validated_data)
    user.set_password(data.validated_data["password"])
    try:
        with transaction.atomic():
            user.save()
    except IntegrityError:
        return Response(
            {"detail": "A user with this username or email already exists."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    access, refresh = token.create_tokens(
        id=user.id,
        username=user.username,
        email=user.email,
    )
    return _token_response(access, refresh)


@extend_schema(request=LoginUser, responses=TokenResponse)
@api_view(["POST"])
@authentication_classes([])
def login(request: Request):
    data = LoginUser(data=request.data)
    data.is_valid(raise_exception=True)

    user = authenticate(
        request,
        field=data.validated_data["field"],
        password=data.validated_data["password"],
    )
    if user is None:
        return Response(status=status.HTTP_401_UNAUTHORIZED)

    access, refresh = token.create_tokens(
        id=user.id,
        username=user.username,
        email=user.email,
    )
    return _token_response(access, refresh)


@extend_schema(responses=UserSerializer)
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_me(request: Request):
    return Response(UserSerializer(request.user, read_only=True).data)


class UserMixin(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer

    filter_backends = [filters.SearchFilter, filters.OrderingFilter, DjangoFilterBackend]
    search_fields = ["username", "email"]
    filterset_fields = ["username", "email", "id"]
    ordering_fields = "__all__"
