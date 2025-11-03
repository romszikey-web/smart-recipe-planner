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
]