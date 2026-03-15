from rest_framework.throttling import UserRateThrottle


class GenerateRecipeThrottle(UserRateThrottle):
    scope = "generate_recipe"


class RecipeCreateThrottle(UserRateThrottle):
    scope = "recipe_create"


class UploadImageThrottle(UserRateThrottle):
    scope = "upload_image"


class LikeThrottle(UserRateThrottle):
    scope = "like"


class CommentThrottle(UserRateThrottle):
    scope = "comment"


class RatingThrottle(UserRateThrottle):
    scope = "rating"