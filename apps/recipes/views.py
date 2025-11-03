from django.shortcuts import render, redirect, get_object_or_404 
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Recipe
from .forms import RecipeForm
from django.db.models import Q

# Create your views here.
def recipe_list(request):
    recipes = Recipe.objects.all().order_by('-created_at')

    search_query = request.GET.get('search', '')
    if search_query:
        recipes = recipes.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(ingredents__icontains=search_query)
        )

    meal_type = request.GET.get('meal_type', '')
    if meal_type:
        recipes = recipes.filter(meal_type=meal_type)

    dietary_pref = request.GET.get('dietary', '')
    if dietary_pref:
        recipes = recipes.filter(dietary_preferences=dietary_pref)

    max_time = request.GET.get('max_time', '')
    if max_time:
        try:
            recipes = recipes.filter(cooking_time__lte=int(max_time))
        except ValueError:
            pass

    paginator = Paginator(recipes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'recipes': page_obj,
        'search_query': search_query,
        'meal_type': meal_type,
        'dietary_pref': dietary_pref,
        'max_time': max_time,
        'meal_types': Recipe.MEAL_TYPES,
        'dietary_choices': Recipe.DIETARY_CHOICES,
    }
    return render(request, 'recipes/recipe_list.html', context)

def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    ingredents_list = [ing.strip() for ing in recipe.ingredents.split(',') if ing.strip()]

    context = {
        'recipe': recipe,
        'ingredients_list': ingredents_list
    }
    return render(request, 'recipes/recipe_detail.html', context)

@login_required
def recipe_create(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()
            messages.success(request, 'Recipe created succesfully!')
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm()

    context = {
        'form': form,
        'title': 'Create New Recipe',
        'button_text': 'Create Recipe',
    }
    return render(request, 'recipes/recipe_form.html', context)

@login_required
def recipe_update(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        messages.error(request, 'You can only edit your own recipes')
        return redirect('recipe_detail', pk=recipe.pk)
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, 'Recipe updated successfully')
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)

    context = {
        'form': form,
        'recipe': recipe,
        'title': 'Edit Recipe',
        'button_text': 'Update Recipe',
    }
    return render(request, 'recipes/recipe_form.html', context)

@login_required
def recipe_delete(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        messages.error(request, 'You can only delete your own recipes.')
        return redirect('recipe_detail', pk=recipe.pk)
    
    if request.method == 'POST':
        recipe.delete()
        messages.success(request, 'Recipe deleted successfully!')
        return redirect('recipe_list')
    
    context = {
        'recipe': recipe,
    }
    return render(request, 'recipes/recipe_confirm_delete.html', context)

@login_required
def my_recipes(request):
    recipes = Recipe.objects.filter(author=request.user).order_by('-created_at')

    search_query = request.GET.get('search', '')
    if search_query:
        recipes = recipes.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(ingredents__icontains=search_query)
        )

    meal_type = request.GET.get('meal_type', '')
    if meal_type:
        recipes = recipes.filter(meal_type=meal_type)

    dietary_pref = request.GET.get('dietary', '')
    if dietary_pref:
        recipes = recipes.filter(dietary_preferences=dietary_pref)

    max_time = request.GET.get('max_time', '')
    if max_time:
        try:
            recipes = recipes.filter(cooking_time__lte=int(max_time))
        except ValueError:
            pass

    paginator = Paginator(recipes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'recipes': page_obj,
        'search_query': search_query,
        'meal_type': meal_type,
        'dietary_pref': dietary_pref,
        'max_time': max_time,
        'meal_types': Recipe.MEAL_TYPES,
        'dietary_choices': Recipe.DIETARY_CHOICES,
    }
    return render(request, 'recipes/recipe_list.html', context)

def user_recipes(request, user_id):
    from django.contrib.auth import get_user_model
    User = get_user_model()

    author = get_object_or_404(User, id=user_id )
    recipes = Recipe.objects.filter(author=author).order_by('-created_at')
    
    search_query = request.GET.get('search', '')
    if search_query:
        recipes = recipes.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(ingredents__icontains=search_query)
        )

    meal_type = request.GET.get('meal_type', '')
    if meal_type:
        recipes = recipes.filter(meal_type=meal_type)

    dietary_pref = request.GET.get('dietary', '')
    if dietary_pref:
        recipes = recipes.filter(dietary_preferences=dietary_pref)

    max_time = request.GET.get('max_time', '')
    if max_time:
        try:
            recipes = recipes.filter(cooking_time__lte=int(max_time))
        except ValueError:
            pass

    paginator = Paginator(recipes, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'recipes': page_obj,
        'search_query': search_query,
        'meal_type': meal_type,
        'dietary_pref': dietary_pref,
        'max_time': max_time,
        'meal_types': Recipe.MEAL_TYPES,
        'dietary_choices': Recipe.DIETARY_CHOICES,
    }
    return render(request, 'recipes/recipe_list.html', context)