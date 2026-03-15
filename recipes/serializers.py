from django.db import transaction
from rest_framework import serializers

from .models import *


class GenerateRecipeSerializer(serializers.Serializer):
    ingredients = serializers.ListField(child=serializers.CharField())
    meal_type   = serializers.CharField()
    tools       = serializers.ListField(child=serializers.CharField())
    max_time    = serializers.IntegerField()
    difficulty  = serializers.CharField()
    mode        = serializers.ChoiceField(choices=["Strict", "Gourmet"])


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Ingredient
        fields = ["id", "name"]

    def validate_name(self, value):
        value = value.strip().lower()
        if Ingredient.objects.filter(name=value).exists():
            raise serializers.ValidationError( "This ingredient already exists." )
        return value


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = ["id", "name"]
    
    def validate_name(self, value):
        value = value.strip().lower()
        if Category.objects.filter(name=value).exists():
            raise serializers.ValidationError( "This category already exists." )
        return value



class RecipeIngredientSerializer(serializers.ModelSerializer):
    ingredient_name = serializers.CharField(source="ingredient.name")

    class Meta:
        model = RecipeIngredient
        fields = ["ingredient_name", "quantity"]

class RecipeUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "avatar"]



class RecipeSerializer(serializers.ModelSerializer):
    user = RecipeUserSerializer(read_only=True)
    ingredients = RecipeIngredientSerializer(
        source="recipe_ingredients",
        many=True,
        read_only=True
    )
    calories = serializers.IntegerField(read_only=True)
    category = serializers.StringRelatedField()

    class Meta:
        model  = Recipe
        fields = "__all__"


class RecipeCreateSerializer(serializers.ModelSerializer):
    class RecipeIngredientCreateSerializer(serializers.ModelSerializer):
        class Meta:
            model  = RecipeIngredient
            fields = ("ingredient", "quantity")
    
    recipe_ingredients = RecipeIngredientCreateSerializer(many=True)

    def validate_recipe_ingredients(self, value):
        if not value:
            raise serializers.ValidationError("Recipe must have at least one ingredient.")
        return value
    
    def create(self, validated_data):
        ingredients_data = validated_data.pop("recipe_ingredients")
        with transaction.atomic():
            recipe           = Recipe.objects.create(**validated_data)
            for ing in ingredients_data:
                RecipeIngredient.objects.create(recipe=recipe, **ing)
        return recipe
    
    class Meta:
        model  = Recipe
        fields = [
            "recipe_ingredients",
            "title",
            "description",
            "category",
            "meal_type",
            "difficulty",
            "cooking_time",
            "protein",
            "carbs",
            "fat",
        ]


#this serializer for adding image to recipe
class RecipeImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = ["image"]


class RecipeUpdateSerializer(serializers.ModelSerializer):
    class RecipeIngredientCreateSerializer(serializers.ModelSerializer):
        class Meta:
            model  = RecipeIngredient
            fields = ("ingredient", "quantity")
    
    recipe_ingredients = RecipeIngredientCreateSerializer(many=True, required=False)

    def update(self, instance, validated_data):
        ingredients_data = validated_data.pop("recipe_ingredients", None)
        with transaction.atomic():
            instance         = super().update(instance, validated_data)
            if ingredients_data is not None:
                instance.recipe_ingredients.all().delete()
                for ing in ingredients_data:
                    RecipeIngredient.objects.create(recipe=instance, **ing)

        return instance
    
    class Meta:
        model  = Recipe
        fields = [
            "recipe_ingredients",
            "title",
            "description",
            "category",
            "meal_type",
            "difficulty",
            "cooking_time",
            "protein",
            "carbs",
            "fat",
        ]


class LikeSerializer(serializers.ModelSerializer):
    user = RecipeUserSerializer(read_only=True)
    class Meta:
        model  = recipe_like
        fields = "__all__"
        read_only_fields = ["id", "created_at", "user", "updated_at"]


class RecipeCommentSerializer(serializers.ModelSerializer):
    user = RecipeUserSerializer(read_only=True)
    class Meta:
        model = recipe_comment
        fields = "__all__"
        read_only_fields = ["id", "user", "recipe", "created_at", "updated_at"]


class RecipeRatingSerializer(serializers.ModelSerializer):
    user = RecipeUserSerializer(read_only=True)
    class Meta:
        model = recipe_rating
        fields = "__all__"
        read_only_fields = ["id", "user", "recipe", "created_at", "updated_at"]