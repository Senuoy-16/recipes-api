from django.contrib import admin

from users.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id","first_name", "last_name", "username", "email", "is_active"]
    search_fields = ["username", "email", "first_name", "last_name"]