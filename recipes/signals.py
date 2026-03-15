from django.db.models import Avg, Count, F
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Comment, Like, Rating, Recipe

# ===============================
# LIKES
# ===============================

@receiver(post_save, sender=Like)
def increase_likes_count(sender, instance, created, **kwargs):
    if created:
        Recipe.objects.filter(pk=instance.recipe_id).update(
            likes_count=F("likes_count") + 1
        )


@receiver(post_delete, sender=Like)
def decrease_likes_count(sender, instance, **kwargs):
    Recipe.objects.filter(pk=instance.recipe_id).update(
        likes_count=F("likes_count") - 1
    )


# ===============================
# COMMENTS
# ===============================

@receiver(post_save, sender=Comment)
def increase_comments_count(sender, instance, created, **kwargs):
    if created:
        Recipe.objects.filter(pk=instance.recipe_id).update(
            comments_count=F("comments_count") + 1
        )


@receiver(post_delete, sender=Comment)
def decrease_comments_count(sender, instance, **kwargs):
    Recipe.objects.filter(pk=instance.recipe_id).update(
        comments_count=F("comments_count") - 1
    )


# ===============================
# RATINGS
# ===============================

@receiver(post_save, sender=Rating)
def update_rating_on_save(sender, instance, created, **kwargs):
    recipe = instance.recipe

    if created:
        # Increment count and recalc average
        recipe.refresh_from_db(fields=['ratings_count', 'average_rating'])
        new_count = recipe.ratings_count + 1
        new_avg = (recipe.average_rating * recipe.ratings_count + instance.value) / new_count

        Recipe.objects.filter(pk=recipe.pk).update(
            ratings_count=new_count,
            average_rating=new_avg
        )
    else:
        # Rating update: recalc average incrementally
        # Fetch old value from database
        old_value = Rating.objects.get(pk=instance.pk).value
        recipe.refresh_from_db(fields=['ratings_count', 'average_rating'])
        total_sum = recipe.average_rating * recipe.ratings_count - old_value + instance.value
        new_avg = total_sum / recipe.ratings_count

        Recipe.objects.filter(pk=recipe.pk).update(
            average_rating=new_avg
        )


@receiver(post_delete, sender=Rating)
def update_rating_on_delete(sender, instance, **kwargs):
    recipe = instance.recipe
    recipe.refresh_from_db(fields=['ratings_count', 'average_rating'])

    if recipe.ratings_count <= 1:
        # Last rating deleted
        Recipe.objects.filter(pk=recipe.pk).update(
            ratings_count=0,
            average_rating=0
        )
    else:
        # Decrement count and recalc average
        new_count = recipe.ratings_count - 1
        new_avg = (recipe.average_rating * recipe.ratings_count - instance.value) / new_count

        Recipe.objects.filter(pk=recipe.pk).update(
            ratings_count=new_count,
            average_rating=new_avg
        )