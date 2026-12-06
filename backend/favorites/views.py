from django.db.models import F, OuterRef, Subquery
from django.db.utils import IntegrityError
from rest_framework.exceptions import ValidationError
from rest_framework import mixins, viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from favorites.serializers import FavoritesSerializers
from user.security import IsOwnerOrReadOnly
from favorites.models import Favorites
from book.models import Book

class FavoritesMixin(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]
    
    queryset = Favorites.objects.all()
    serializer_class = FavoritesSerializers
    
    filter_backends = [filters.SearchFilter, DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = "__all__"
    filterset_fields = "__all__"
    
    def perform_create(self, serializer: FavoritesSerializers):
        try:
            favorite = serializer.save(user=self.request.user)
        except IntegrityError as e:
            raise ValidationError(str(e))

        Book.objects.filter(pk=favorite.book_id).update(
            count_favorites=F("count_favorites") + 1
        )
        favorite.book.refresh_from_db(fields=["count_favorites"])
    
    def perform_destroy(self, instance: FavoritesSerializers):
        book_id = instance.book_id
        super().perform_destroy(instance)
        Book.objects.filter(pk=book_id, count_favorites__gt=0).update(
            count_favorites=F("count_favorites") - 1
        )