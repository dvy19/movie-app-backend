from rest_framework import serializers
from .models import MoviePost
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import MoviePost, Notification, MovieReviews


User = get_user_model()

class PostAuthorSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source="details.name", read_only=True)
    profile = serializers.ImageField(source="details.profile", read_only=True)
    city = serializers.CharField(source="details.city", read_only=True)
    id=serializers.CharField(source="details.id" , read_only=True)

    class Meta:
        model = User
        fields = ["name", "profile", "city" , "id"]


class MoviePostSerializer(serializers.ModelSerializer):
    user = PostAuthorSerializer(read_only=True)
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()

    is_liked = serializers.SerializerMethodField()

    class Meta:
        model = MoviePost
        fields = [
            "id",
            "user",
            "image",
            "title",
            "content",
            "category",
            "likes_count",
            "comments_count",
            'is_liked'
        ]
        read_only_fields = ["user"]

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_is_liked(self, obj):
        request = self.context.get('request')

        if request and request.user.is_authenticated:
            return obj.likes.filter(user=request.user).exists()

        return False

    def get_comments_count(self, obj):
        return obj.comments.count()

class NotificationSerializer(serializers.ModelSerializer):
    sender_username = serializers.CharField(source='sender.username', read_only=True)
    
    class Meta:
        model = Notification
        fields = ['id', 'sender_username', 'post', 'message', 'is_read', 'created_at']
        read_only_fields = ['id', 'recipient', 'sender', 'post', 'message', 'created_at']

class MovieReviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = MovieReviews
        fields = [
            'id',
            'rating',
            'review',
            'tmdb_movie_id',
            'created_at',
            'updated_at',
            'user'
        ]

        read_only_fields = ['user', 'created_at', 'updated_at']