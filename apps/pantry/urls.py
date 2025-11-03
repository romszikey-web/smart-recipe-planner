
from django.urls import path
from . import views


urlpatterns = [
    # Pantry Dashboard
    path('', views.pantry_dashboard, name='dashboard'),
    
    # Pantry Item Management
    path('item/add/', views.pantry_item_add, name='pantry_item_add'),
    path('item/<int:pk>/edit/', views.pantry_item_edit, name='pantry_item_edit'),
    path('item/<int:pk>/delete/', views.pantry_item_delete, name='pantry_item_delete'),
    path('item/<int:pk>/use/', views.pantry_item_use, name='pantry_item_use'),
    
    # Recipe Matching
    path('recipes/', views.recipes_from_pantry, name='recipes_from_pantry'),
    path('recipe/<int:recipe_id>/add-missing/', views.add_missing_to_shopping_list, name='add_missing_to_shopping_list'),
    
    # Shopping List
    path('shopping-list/', views.shopping_list_view, name='shopping_list'),
    path('shopping-list/add/', views.shopping_list_add_item, name='shopping_list_add_item'),
    path('shopping-list/<int:pk>/toggle/', views.shopping_list_toggle_item, name='shopping_list_toggle_item'),
    path('shopping-list/<int:pk>/delete/', views.shopping_list_delete_item, name='shopping_list_delete_item'),
]