import magic
from pathlib import Path

from django.db.models import OuterRef, Subquery
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import (
    api_view,
    parser_classes,
    permission_classes,
)
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response

from book.models import Book
from book.serializers import BookSerializers, SuccessResponse, UploadFile
from favorites.models import Favorites
from user.security import IsOwnerOrReadOnly


def _check_owner(request: Request, book: Book) -> Response | None:
    if book.user_id != request.user.id:
        return Response(status=status.HTTP_403_FORBIDDEN)
    return None


@extend_schema(request=UploadFile, responses={200: SuccessResponse})
@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
@permission_classes([IsAuthenticated])
def update_document(request: Request):
    data = UploadFile(data=request.data)
    data.is_valid(raise_exception=True)

    file = data.validated_data["file"]
    header = file.read(2048)
    file.seek(0)
    suffix = Path(file.name).suffix
    if magic.from_buffer(header, mime=True) != "application/pdf":
        return Response(status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    try:
        book = Book.objects.get(id=data.validated_data["book_id"])
    except Book.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    denied = _check_owner(request, book)
    if denied is not None:
        return denied

    book.document.save(f"book-document-{book.pk}{suffix}", file)
    return Response({"success": True})


@extend_schema(request=UploadFile, responses={200: SuccessResponse})
@api_view(["POST"])
@parser_classes([MultiPartParser, FormParser])
@permission_classes([IsAuthenticated])
def update_image(request: Request):
    data = UploadFile(data=request.data)
    data.is_valid(raise_exception=True)

    file = data.validated_data["file"]
    header = file.read(2048)
    file.seek(0)
    suffix = Path(file.name).suffix
    allowed = {
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/svg",
        "image/svg+xml",
    }
    if magic.from_buffer(header, mime=True) not in allowed:
        return Response(status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    try:
        book = Book.objects.get(id=data.validated_data["book_id"])
    except Book.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    denied = _check_owner(request, book)
    if denied is not None:
        return denied

    book.photo.save(f"book-image-{book.pk}{suffix}", file)
    return Response({"success": True})


class BookMixin(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    queryset = Book.objects.select_related("user")
    serializer_class = BookSerializers
    ordering = ["-create_at"]

    filter_backends = [filters.SearchFilter, DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = [
        "name",
        "description",
        "author",
        "user_id",
        "pub_date",
        "create_at",
        "count_favorites",
    ]
    filterset_fields = [
        "name",
        "description",
        "author",
        "user_id",
        "pub_date",
        "create_at",
        "count_favorites",
    ]
    search_fields = ["name", "description", "author"]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_authenticated:
            return queryset
        return queryset.annotate(
            favorite_id=Subquery(
                Favorites.objects.filter(
                    user=self.request.user,
                    book=OuterRef("pk"),
                ).values("id")[:1]
            )
        )
