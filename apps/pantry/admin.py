from django.contrib import admin
from .models import (
    IngredientCategory,
    Ingredient,
    PantryItem,
    ShoppingList,
    ShoppingListItem,
    PantryHistory,
)

# --- Ingredient Category ---
@admin.register(IngredientCategory)
class IngredientCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon')
    search_fields = ('name',)

# --- Ingredient ---
@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'default_unit', 'typical_shelf_life_days')
    list_filter = ('category',)
    search_fields = ('name',)

# --- Pantry Item ---
@admin.register(PantryItem)
class PantryItemAdmin(admin.ModelAdmin):
    list_display = ('user', 'ingredient', 'quantity', 'unit', 'location', 'expiration_date', 'is_expired')
    list_filter = ('location', 'ingredient', 'user')
    search_fields = ('ingredient__name', 'user__username')
    readonly_fields = ('created_at', 'updated_at')

# --- Shopping List ---
@admin.register(ShoppingList)
class ShoppingListAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'is_completed', 'created_at')
    list_filter = ('is_completed', 'created_at')
    search_fields = ('name', 'user__username')

# --- Shopping List Item ---
@admin.register(ShoppingListItem)
class ShoppingListItemAdmin(admin.ModelAdmin):
    list_display = ('shopping_list', 'display_name', 'quantity', 'unit', 'is_purchased')
    list_filter = ('is_purchased',)
    search_fields = ('custom_item_name', 'ingredient__name')

# --- Pantry History ---
@admin.register(PantryHistory)
class PantryHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'ingredient', 'action', 'quantity', 'unit', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('ingredient__name', 'user__username')
    readonly_fields = ('timestamp',)
