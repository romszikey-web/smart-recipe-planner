from django.urls import path
from . import views

urlpatterns = [
    path('', views.recipe_list, name='recipe_list'),
    path('<int:pk>/', views.recipe_detail, name='recipe_detail'),
    path('new/', views.recipe_create, name='recipe_create'),
    path('<int:pk>/edit/', views.recipe_update, name='recipe_update'),
    path('<int:pk>/delete/',views.recipe_delete, name='recipe_delete'),
    path('my-recipes/', views.my_recipes, name='my_recipes'),
    path('author/<int:user_id>/', views.user_recipes, name='user_recipes'),

    path('browse/', views.browse_external_recipes, name='browse_external_recipes'),
    path('external/<str:meal_id>/', views.external_recipe_detail, name='external_recipe_detail'),
    path('search-by-pantry/', views.search_recipes_by_pantry, name='search_recipes_by_pantry'),
    path('save/<str:meal_id>/', views.save_external_recipe, name='save_external_recipe'),
]
