from django.db import models
from django.conf import settings

# Create your models here.

class MoviePost(models.Model):

    user=models.ForeignKey("users.CustomUser" , on_delete=models.CASCADE , related_name="post")

    image=models.ImageField( upload_to='post/' , blank=True , null=True)

    title=models.CharField(max_length=30)

    content=models.CharField(max_length=200)

    category=models.CharField(max_length=40 ,  blank=True,
    default="")

    def __str__(self):
        return {self.title}


class Comment(models.Model):
    post = models.ForeignKey(MoviePost, on_delete=models.CASCADE, related_name="comments")

    # The user who wrote the comment (NOT the post owner)
    user = models.ForeignKey("users.CustomUser", on_delete=models.CASCADE, related_name="comments")
    content = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user} on {self.post.title}"


class Like(models.Model):
    post = models.ForeignKey(MoviePost, on_delete=models.CASCADE, related_name="likes")
    user = models.ForeignKey("users.CustomUser", on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Ensures a user can only like a specific post once
        unique_together = ('post', 'user')

    def __str__(self):
        return f"{self.user} liked {self.post.title}"


class Notification(models.Model):
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="notifications"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="sent_notifications"
    )
    post = models.ForeignKey(
        'MoviePost', 
        on_delete=models.CASCADE, 
        blank=True, 
        null=True
    )
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.recipient}: {self.message}"

'''
related_name="comments" lets you easily access all comments for a post using post.comments.all().

related_name="likes" lets you fetch all likes for a post using post.likes.all() or count them using post.likes.count().
'''

'''

to find the person who liked or commented
commenter = comment.user 
liker = like.user

to find the post owner
comment.post.user
like.post.user

To see all comments/likes made by a specific user:

user_comments = customer_user.user_comments.all()
user_likes = customer_user.user_likes.all()
'''

'''
handle likes and comments count dynamically

total_likes = post.likes.count()
total_comments = post.comments.count()
'''


class MovieReviews(models.Model):

    user=models.ForeignKey("users.CustomUser" , on_delete=models.CASCADE , related_name="movie_reviews")

    tmdb_movie_id = models.PositiveIntegerField()

    rating = models.PositiveSmallIntegerField()

    review = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "tmdb_movie_id")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.tmdb_movie_id}"

    



