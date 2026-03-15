from django.contrib.auth import get_user_model
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

User = get_user_model()


class Ingredient(models.Model):
    name = models.CharField(max_length=200, unique=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        self.name = self.name.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        self.name = self.name.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Recipe(models.Model):
    MEAL_CHOICES = [
        ("breakfast", "Breakfast"),
        ("lunch", "Lunch"),
        ("dinner", "Dinner"),
        ("snack", "Snack"),
    ]

    DIFFICULTY_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="recipes"
    )

    ingredients = models.ManyToManyField(
        Ingredient,
        through="RecipeIngredient",
        related_name="recipes"
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recipes"
    )

    title       = models.CharField(max_length=255)
    description = models.TextField()
    image       = models.ImageField(upload_to="recipes/", null=True, blank=True)

    meal_type   = models.CharField(max_length=50, choices=MEAL_CHOICES)
    difficulty  = models.CharField(max_length=50, choices=DIFFICULTY_CHOICES)

    cooking_time = models.PositiveIntegerField( validators=[MinValueValidator(1)], help_text="in minutes" )

    protein  = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)], help_text="in grammes")
    carbs    = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)], help_text="in grammes")
    fat      = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0)], help_text="in grammes")


    likes_count    = models.PositiveIntegerField(default=0)
    comments_count = models.PositiveIntegerField(default=0)
    ratings_count  = models.PositiveIntegerField(default=0)
    average_rating = models.DecimalField( default=0, max_digits=3, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(5)])

    is_active       = models.BooleanField(default=True)
    is_ai_generated = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    @property
    def calories(self):
        protein = self.protein or 0
        carbs = self.carbs or 0
        fat = self.fat or 0
        return (protein * 4) + (carbs * 4) + (fat * 9)

    class Meta:
        ordering = ["-created_at"]
        indexes  = [
            models.Index(fields=["meal_type"]),
            models.Index(fields=["difficulty"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["meal_type", "difficulty"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(likes_count__gte=0),
                name="likes_count_gte_0"
            ),
            models.CheckConstraint(
                condition=Q(comments_count__gte=0),
                name="comments_count_gte_0"
            ),
            models.CheckConstraint(
                condition=Q(ratings_count__gte=0),
                name="ratings_count_gte_0"
            ),
        ]

    def __str__(self):
        return self.title


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="recipe_ingredients"
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name="ingredient_recipes"
    )
    quantity = models.CharField(max_length=100)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["recipe", "ingredient"],
                name="unique_recipe_ingredient"
            )
        ]

    def __str__(self):
        return f"{self.quantity} of {self.ingredient.name} for {self.recipe.title}"


class recipe_like(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="likes"
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="likes"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipe"],
                name="unique_user_like"
            )
        ]
        indexes = [
            models.Index(fields=["recipe"]),
            models.Index(fields=["user"]),
        ]


class recipe_comment(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    content    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    is_hidden = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes  = [
            models.Index(fields=["recipe"]),
            models.Index(fields=["user"]),
        ]


class recipe_rating(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="ratings"
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="ratings"
    )
    value = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipe"],
                name="unique_user_rating"
            )
        ]
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipe"]),
            models.Index(fields=["user"]),
        ]

