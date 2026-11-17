from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from comment.models import Comment
from comment.serializers import CommentSerializers
from user.security import IsOwnerOrReadOnly


class CommentMixin(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    queryset = Comment.objects.select_related("user", "book")
    serializer_class = CommentSerializers
    ordering = ["-create_at"]

    filter_backends = [filters.SearchFilter, DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = "__all__"
    filterset_fields = "__all__"
    search_fields = ["content"]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
