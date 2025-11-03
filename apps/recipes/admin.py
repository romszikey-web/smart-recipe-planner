from django.contrib import admin
from .models import Recipe

# Register your models here.
@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'meal_type', 'dietary_preferences', 'cooking_time', 'servings', 'created_at')
    list_filter = ('meal_type', 'dietary_preferences', 'created_at')
    search_fields = ('title', 'ingredients', 'instructions')