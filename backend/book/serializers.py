from rest_framework import serializers

from book.models import Book
from user.serializers import UserSerializer


class BookSerializers(serializers.ModelSerializer):
    name = serializers.CharField(min_length=4, max_length=50)
    description = serializers.CharField(
        max_length=500,
        required=False,
        allow_null=True,
        allow_blank=True,
    )
    author = serializers.CharField(min_length=2, max_length=100)
    user = UserSerializer(default=serializers.CurrentUserDefault(), read_only=True)
    photo = serializers.FileField(read_only=True)
    document = serializers.FileField(read_only=True)
    count_favorites = serializers.IntegerField(read_only=True)
    favorite_id = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Book
        fields = "__all__"


class UploadFile(serializers.Serializer):
    book_id = serializers.IntegerField()
    file = serializers.FileField()


class SuccessResponse(serializers.Serializer):
    success = serializers.BooleanField()
