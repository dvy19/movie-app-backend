from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator  # Add MaxValueValidator if needed
# Create your models here.
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin

from django.conf import settings

# This manager handles creating regular users and superusers
class CustomUserManager(BaseUserManager):

    def create_user(self, email, password, role=None, **extra_fields):

        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, role=role, **extra_fields)
        user.set_password(password)  # hashes the password
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(email, password, role="admin", **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):

    # Role choices
    
    USER = "user"
    ADMIN = "admin"

    ROLE_CHOICES = [
        (USER, "User"),
        (ADMIN, "Admin")
    ]

    email    = models.EmailField(unique=True)
    role     = models.CharField(max_length=20, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    is_staff  = models.BooleanField(default=False)

    objects = CustomUserManager()

    USERNAME_FIELD  = "email"       # login with email instead of username
    REQUIRED_FIELDS = []            # no extra required fields for createsuperuser

    def __str__(self):
        return f"{self.email} ({self.role})"


class UserDetails(models.Model):

    # with ForeignKey a user can have multiple records, hence not used
    user=models.OneToOneField(CustomUser , on_delete=models.CASCADE , related_name="details")

    name=models.CharField(max_length=30)

    profile=models.ImageField( upload_to='profiles/' , blank=True , null=True)

    gender=models.CharField(max_length=10 )

    city=models.CharField(max_length=80)

    country=models.CharField(max_length=100 , blank=True)

    def __str__(self):
        return self.name

class Survey(models.Model):

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('closed', 'Closed'),
    ]

    title = models.CharField(max_length=255, default="Movie Survey")

    # TMDB movie details
    tmdb_movie_id = models.PositiveIntegerField(unique=True)
    movie = models.CharField(max_length=255)
    movieOverview = models.TextField(blank=True)
    release_date = models.DateField(null=True, blank=True)

    start_date = models.DateTimeField(blank=True , null=True)
    end_date = models.DateTimeField(blank=True , null=True)

    poster_path = models.CharField(max_length=255, blank=True)
    backdrop_path = models.CharField(max_length=255, blank=True)

    # Survey details
    rating = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )

    surveyDescription = models.TextField(max_length=500 , default="")

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_surveys'
    )

    def __str__(self):
        return f"{self.movie} Survey ({self.status})"

    class Meta:
        ordering = ['-created_at']


class SurveyQuestion(models.Model):
    survey = models.ForeignKey(
        Survey,
        on_delete=models.CASCADE,
        related_name='survey_questions'
    )

    question_text = models.CharField(max_length=255) 
    choice_1 = models.CharField(max_length=255)
    choice_2 = models.CharField(max_length=255)
    choice_3 = models.CharField(max_length=255)
    choice_4 = models.CharField(max_length=255)

    order = models.PositiveIntegerField(default=1) 

    def __str__(self):
        return f"Q{self.order}: {self.question_text}"

    class Meta:
        ordering = ['order']
        unique_together = ('survey', 'order') 


class UserSurveyResponse(models.Model):
    user = models.ForeignKey(
        'users.CustomUser',
        on_delete=models.CASCADE,
        related_name='survey_responses'
    )

    question = models.ForeignKey(
        SurveyQuestion,
        on_delete=models.CASCADE,
        related_name='responses'
    )

    selected_choice = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    has_attended = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'question'],
                name='unique_user_question_response'
            )
        ]

    def __str__(self):
        status = "Attended" if self.has_attended else "Not Attended"
        return f"{self.user} - {self.question} ({status})"

    


class PasswordResetOTP(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="password_reset_otps"
    )

    otp = models.CharField(max_length=128)

    created_at = models.DateTimeField(auto_now_add=True)

    is_verified = models.BooleanField(default=False)

    attempts = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Password reset OTP - {self.user.email}"


class Follow(models.Model):

    # can get => a particular user follows whom ?
    # user.following.all()
    follower=models.ForeignKey(
        'users.CustomUser',
        on_delete=models.CASCADE,
        related_name='following'
    )

    # who follows a particular user 
    # user.followers.all();
    following=models.ForeignKey(
        'users.CustomUser',
        on_delete=models.CASCADE,
        related_name="followers"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f"{self.follower} follows {self.following}"