from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import *

recipe_comment_list  = RecipeCommentViewSet.as_view({
    "get": "list",
    "post": "create"
})

recipe_comment_detail = RecipeCommentViewSet.as_view({
    "put": "update",
    "patch": "partial_update",
    "delete": "destroy"
})

recipe_rating_list = RecipeRatingViewSet.as_view({
    "get": "list",
    "post": "create"
})

recipe_rating_detail = RecipeRatingViewSet.as_view({
    "put": "update",
    "patch": "partial_update",
    "delete": "destroy"
})

router = DefaultRouter()
router.register("list"       , RecipeViewSet    )
router.register("ingredients", IngredientViewSet)
router.register("categories" , CategoryViewSet  )


urlpatterns = [
    path("generate/", GenerateRecipeView.as_view()),
    path("<int:recipe_id>/likes/", RecipeLikesView.as_view(), name="recipe_likes"),
    path("<int:recipe_id>/toggle-like/", toggle_like, name="toggle_like"),

    path("<int:recipe_id>/comments/", recipe_comment_list, name="recipe-comments-list"),
    path("<int:recipe_id>/comments/<int:pk>/", recipe_comment_detail, name="recipe-comments-detail"),

    path("<int:recipe_id>/ratings/", recipe_rating_list, name="recipe-ratings-list"),
    path("<int:recipe_id>/ratings/<int:pk>/", recipe_rating_detail, name="recipe-ratings-detail"),
]

urlpatterns += router.urls 