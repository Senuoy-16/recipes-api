from django.contrib import admin

from .models import (Category, Ingredient, Recipe, RecipeIngredient,
                     recipe_comment, recipe_like, recipe_rating)


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 0
    autocomplete_fields = ['ingredient']


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category', 'meal_type', 'difficulty',
        'is_active', 'is_ai_generated', 'created_at'
    )
    list_filter   = ('meal_type', 'difficulty', 'category', 'is_active', 'is_ai_generated')
    search_fields = ('title', 'description', 'user__username', 'category__name')
    autocomplete_fields = ('user', 'category')
    inlines = [RecipeIngredientInline]
    ordering = ('-created_at',)
    readonly_fields = ("calories",)

    def calories(self, obj):
        return str(obj.calories) + " Kcal"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(recipe_like)
class RecipeLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'recipe__title')
    autocomplete_fields = ('user', 'recipe')

@admin.register(recipe_comment)
class RecipeCommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'recipe__title', 'content')
    autocomplete_fields = ('user', 'recipe')

@admin.register(recipe_rating)
class RecipeRatingAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'value')
    list_filter = ('value',)
    search_fields = ('user__username', 'recipe__title')
    autocomplete_fields = ('user', 'recipe')