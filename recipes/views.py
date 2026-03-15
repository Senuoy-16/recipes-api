import hashlib

from django.core.cache import cache
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import (action, api_view, permission_classes,
                                       throttle_classes)
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import ListAPIView
from rest_framework.permissions import (IsAuthenticated,
                                        IsAuthenticatedOrReadOnly)
from rest_framework.response import Response
from rest_framework.views import APIView


from .models import *
from .permissions import IsAdminOrReadOnlyDelete
from .serializers import *
from .tasks import generate_recipe_task, moderate_comment
from .throttles import *
from .filters import RecipeFilter, IsActiveRecipe
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter, SearchFilter

from users.views import CookieJWTAuthentication



class GenerateRecipeView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes   = [GenerateRecipeThrottle]

    def post(self, request):
        serializer = GenerateRecipeSerializer(data=request.data)
        if serializer.is_valid():

            #Generate a cache key based on user + request data
            payload = serializer.validated_data
            user_id = request.user.id
            key_str = f"user:{user_id}:{payload}"
            cache_key = hashlib.md5(key_str.encode()).hexdigest()

            cached_result = cache.get(cache_key)
            if cached_result:
                return Response(cached_result)

            result = generate_recipe_task(payload)

            cache.set(cache_key, result, timeout=3600)

            return Response(result)

        return Response(serializer.errors, status=400)


class IngredientViewSet(viewsets.ModelViewSet):
    queryset           = Ingredient.objects.all()
    serializer_class   = IngredientSerializer
    permission_classes = [IsAdminOrReadOnlyDelete]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset           = Category.objects.all()
    serializer_class   = CategorySerializer
    permission_classes = [IsAdminOrReadOnlyDelete]


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.filter(is_active=True).select_related("user", "category").prefetch_related(
        "recipe_ingredients__ingredient",
        "likes",
        "comments",
        "ratings",
    )
    serializer_class   = RecipeSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


    filter_backends = [
        IsActiveRecipe,
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_class = RecipeFilter

    search_fields = [
        "title",
        "description",
        "ingredients__name",
        "category__name",
    ]

    ordering_fields = [
        "created_at",
        "likes_count",
        "average_rating",
        "cooking_time",
    ]


    def get_throttles(self):
        if self.action == "create":
            return [RecipeCreateThrottle()]

        if self.action == "upload_image":
            return [UploadImageThrottle()]

        return super().get_throttles()


    def get_serializer_class(self):
        if self.action == "create":
            return RecipeCreateSerializer
        if self.action == "update":
            return RecipeUpdateSerializer
        if self.action == "upload_image":
            return RecipeImageSerializer
        
        return super().get_serializer_class()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(
        methods=["POST"],
        detail=True,
        url_path="upload-image"
    )
    def upload_image(self, request, pk=None):
        recipe     = self.get_object()
        serializer = self.get_serializer(recipe, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(["POST"])
@permission_classes([IsAuthenticated])
@throttle_classes([LikeThrottle])
def toggle_like(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    like, created = recipe_like.objects.get_or_create(
        user=request.user,
        recipe=recipe
    )

    if not created:
        like.delete()
        return Response({"message": "Unliked"}, status=status.HTTP_200_OK)

    return Response({"message": "Liked"}, status=status.HTTP_201_CREATED)


class RecipeLikesView(ListAPIView):
    serializer_class = LikeSerializer
    def get_queryset(self):
        recipe_id = self.kwargs["recipe_id"]
        return recipe_like.objects.filter(recipe_id=recipe_id).select_related("user")


class RecipeCommentViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeCommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    authentication_classes = [CookieJWTAuthentication]

    def get_throttles(self):
        if self.action == "create":
            return [CommentThrottle()]
        return super().get_throttles()

    def get_queryset(self):
        recipe_id = self.kwargs.get("recipe_id")
        queryset = recipe_comment.objects.filter(is_hidden=False).select_related("user", "recipe")
        if recipe_id:
            queryset = queryset.filter(recipe_id=recipe_id)
        return queryset

    def perform_create(self, serializer):
        comment = serializer.save(user=self.request.user, recipe_id=self.kwargs.get("recipe_id"))

        # Ensure Celery runs AFTER the DB transaction commits
        transaction.on_commit(
            lambda: moderate_comment.delay(
                comment.id,
                comment.content,
                comment.user.email,
                comment.user.username
            )
        )

    def perform_update(self, serializer):
        if self.get_object().user != self.request.user:
            raise PermissionDenied("You cannot edit this comment")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("You cannot delete this comment")
        instance.delete()


class RecipeRatingViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeRatingSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_throttles(self):
        if self.action == "create":
            return [RatingThrottle()]
        return super().get_throttles()

    def get_queryset(self):
        recipe_id = self.kwargs.get("recipe_id")
        return recipe_rating.objects.filter(recipe_id=recipe_id).select_related("user", "recipe")

    def perform_create(self, serializer):
        recipe_id = self.kwargs.get("recipe_id")
        user = self.request.user

        rating, created = recipe_rating.objects.update_or_create(
            recipe_id=recipe_id,
            user=user,
            defaults={"value": serializer.validated_data["value"]}
        )

        if not created:
            raise ValidationError({
                "detail": "Your rating was updated.",
                "updated_rating": RecipeRatingSerializer(rating).data
            })

    def perform_update(self, serializer):
        if self.get_object().user != self.request.user:
            raise PermissionDenied("You cannot edit this rating")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("You cannot delete this rating")
        instance.delete()

