from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


class UserAccountManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError("User must have an email address.")
        if not username:
            raise ValueError("User must have a username.")

        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_admin', True)
        extra_fields.setdefault('is_superuser', True)

        if not extra_fields.get('is_staff'):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get('is_superuser'):
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, username, password, **extra_fields)


class User(AbstractBaseUser): 
    first_name = models.CharField(max_length=250)
    last_name  = models.CharField(max_length=250)
    username   = models.CharField(max_length=150, unique=True)
    email      = models.EmailField(unique=True)
    avatar     = models.ImageField(upload_to="avatars/", null=True, blank=True)
    date_birth = models.DateField(null=True, blank=True)

    DIET_CHOICES = [
        ("vegan", "Vegan"),
        ("keto", "Keto"),
        ("halal", "Halal"),
        ("high_protein", "High Protein"),
        ("none", "None"),
    ]

    GOAL_CHOICES = [
        ("weight_loss", "Weight Loss"),
        ("muscle_gain", "Muscle Gain"),
        ("maintenance", "Maintenance"),
    ]

    diet_type = models.CharField(max_length=50, choices=DIET_CHOICES, default="none")
    allergies = models.JSONField(default=list, blank=True)
    goal      = models.CharField(max_length=50, choices=GOAL_CHOICES, default="maintenance")

    is_active = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)  # aligns with Django admin

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username",]

    objects = UserAccountManager()

    def __str__(self):
        return self.email

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def has_perm(self, perm, obj=None):
        return self.is_superuser

    def has_module_perms(self, app_label):
        return self.is_superuser