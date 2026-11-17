from django.db import transaction
from django.db.models import F
from django.db.models.functions import Greatest
from django.db.utils import IntegrityError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from book.models import Book
from favorites.models import Favorites
from favorites.serializers import FavoritesSerializers
from user.security import IsOwnerOrReadOnly


class FavoritesMixin(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    serializer_class = FavoritesSerializers
    ordering = ["-create_at"]

    filter_backends = [filters.SearchFilter, DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = "__all__"
    filterset_fields = "__all__"
    search_fields = ["book__name", "book__author"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Favorites.objects.none()
        if not self.request.user.is_authenticated:
            return Favorites.objects.none()
        queryset = Favorites.objects.select_related("book", "book__user")
        user_id = self.request.query_params.get("user")
        if user_id:
            return queryset.filter(user_id=user_id)
        return queryset.filter(user=self.request.user)

    def perform_create(self, serializer: FavoritesSerializers):
        try:
            with transaction.atomic():
                favorite = serializer.save(user=self.request.user)
        except IntegrityError as error:
            raise ValidationError("This book is already in favorites.") from error

        Book.objects.filter(pk=favorite.book_id).update(
            count_favorites=F("count_favorites") + 1
        )

    def perform_destroy(self, instance: Favorites):
        Book.objects.filter(pk=instance.book_id).update(
            count_favorites=Greatest(F("count_favorites") - 1, 0)
        )
        return super().perform_destroy(instance)
