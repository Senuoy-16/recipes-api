import django_filters
from django.db.models import Count, F, FloatField, ExpressionWrapper, Q
from rest_framework.filters import BaseFilterBackend
from .models import Recipe


class IsActiveRecipe(BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        return queryset.filter(is_active=True)


class RecipeFilter(django_filters.FilterSet):

    # multiple ingredients: ?ingredients=egg,tomato,cheese
    ingredients = django_filters.CharFilter(method="filter_ingredients")

    def filter_ingredients(self, queryset, name, value):
        ingredients = [i.strip().lower() for i in value.split(",") if i.strip()]

        queryset = queryset.filter(ingredients__name__in=ingredients)

        queryset = queryset.annotate(
            match_count=Count(
                "ingredients",
                filter=Q(ingredients__name__in=ingredients)
            )
        )

        return queryset.order_by("-match_count").distinct()

    diet = django_filters.CharFilter(method="filter_diet")

    def filter_diet(self, queryset, name, value):

        if value == "high_protein":
            return queryset.filter(protein__gte=30)

        if value == "low_carb":
            return queryset.filter(carbs__lte=20)

        if value == "low_fat":
            return queryset.filter(fat__lte=10)

        if value == "keto":
            return queryset.filter(carbs__lte=10, fat__gte=20)

        return queryset

    calories_min = django_filters.NumberFilter(method="filter_calories_min")
    calories_max = django_filters.NumberFilter(method="filter_calories_max")

    def annotate_calories(self, queryset):
        return queryset.annotate(
            calories_calc=ExpressionWrapper(
                (F("protein") * 4) + (F("carbs") * 4) + (F("fat") * 9),
                output_field=FloatField()
            )
        )

    def filter_calories_min(self, queryset, name, value):
        queryset = self.annotate_calories(queryset)
        return queryset.filter(calories_calc__gte=value)

    def filter_calories_max(self, queryset, name, value):
        queryset = self.annotate_calories(queryset)
        return queryset.filter(calories_calc__lte=value)


    cooking_time_min = django_filters.NumberFilter(
        field_name="cooking_time", lookup_expr="gte"
    )

    cooking_time_max = django_filters.NumberFilter(
        field_name="cooking_time", lookup_expr="lte"
    )

    protein_min = django_filters.NumberFilter(
        field_name="protein", lookup_expr="gte"
    )

    protein_max = django_filters.NumberFilter(
        field_name="protein", lookup_expr="lte"
    )

    carbs_min = django_filters.NumberFilter(
        field_name="carbs", lookup_expr="gte"
    )

    carbs_max = django_filters.NumberFilter(
        field_name="carbs", lookup_expr="lte"
    )

    fat_min = django_filters.NumberFilter(
        field_name="fat", lookup_expr="gte"
    )

    fat_max = django_filters.NumberFilter(
        field_name="fat", lookup_expr="lte"
    )

    category = django_filters.CharFilter(
        field_name="category__name",
        lookup_expr="icontains"
    )

    ingredient = django_filters.CharFilter(
        field_name="ingredients__name",
        lookup_expr="icontains"
    )

    class Meta:
        model = Recipe

        fields = {
            "meal_type": ["icontains"],
            "difficulty": ["icontains"],
            "is_ai_generated": ["exact"],
        }