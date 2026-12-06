from rest_framework import serializers

from user.serializers import UserSerializer
from book.models import Book

class BookSerializers(serializers.ModelSerializer):
    name: str = serializers.CharField(min_length=4, max_length=50)
    user = UserSerializer(default=serializers.CurrentUserDefault(), read_only=True)
    photo = serializers.FileField(read_only=True)
    document = serializers.FileField(read_only=True)
    count_favorites = serializers.IntegerField(read_only=True)
    favorite_id: int = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Book
        fields = "__all__"
        extra_kwargs = {
            "description": {
                "required": False,
                "allow_null": True,
                "allow_blank": True,
            },
        }
        
class UploadFile(serializers.Serializer):
    book_id: int = serializers.IntegerField()
    file = serializers.FileField()