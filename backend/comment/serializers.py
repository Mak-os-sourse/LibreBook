from rest_framework import serializers

from book.models import Book
from comment.models import Comment
from user.serializers import UserSerializer


class CommentSerializers(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())
    content = serializers.CharField(max_length=500)

    class Meta:
        model = Comment
        fields = "__all__"
