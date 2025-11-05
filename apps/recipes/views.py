from django.shortcuts import render, redirect, get_object_or_404 
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Recipe
from .forms import RecipeForm
from django.db.models import Q
from apps.pantry.models import PantryItem
from .api_service import MealDBService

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

@login_required
def browse_external_recipes(request):
    search_query = request.GET.get('search', '')
    category = request.GET.get('category', '')

    recipes = []
    categories = []

    if search_query:
        recipes = MealDBService.search_by_name(search_query)
    elif category:
        recipes = MealDBService.filter_by_category(category)
    else:
        categories = MealDBService.get_categories()

    context = {
        'recipes': recipes,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category,
    }
    return render(request, 'recipes/browse_external.html', context)

@login_required
def external_recipe_detail(request, meal_id):
    recipe = MealDBService.get_recipe_details(meal_id)

    if not recipe:
        messages.error(request, 'Recipe not found!')
        return redirect('browse_external_recipes')
    
    ingredients = []
    for i in range(1, 21):
        ingredient = recipe.get(f'strIngredient{i}', '').strip()
        measure = recipe.get(f'strMeasure{i}', '').strip()

        if ingredient:
            ingredients.append({
                'name': ingredient,
                'measure': measure
            })

    user_pantry = PantryItem.objects.filter(
        user=request.user
    ).values_list('ingredient__name', flat=True)
    
    pantry_set = set(ing.lower() for ing in user_pantry)

    for ing in ingredients:
        ing_name = ing['name'].lower()
        ing['in_pantry'] = any(
            pantry_ing in ing_name or ing_name in pantry_ing
            for pantry_ing in pantry_set
        )

    total_ingredients = len(ingredients)
    matching_ingredients = sum(1 for ing in ingredients if ing['in_pantry'])
    match_percentage = (matching_ingredients / total_ingredients * 100) if total_ingredients > 0 else 0

    context = {
        'recipe': recipe,
        'ingredients': ingredients,
        'match_percentage': round(match_percentage, 1),
        'matching_count': matching_ingredients,
        'total_count': total_ingredients,
    }
    return render(request, 'recipes/external_recipe_detail.html', context)

@login_required
def search_recipes_by_pantry(request):
    pantry_items = PantryItem.objects.filter(
        user=request.user
    ).select_related('ingredient')

    pantry_ingredient_names = [
        item.ingredient.name
        for item in pantry_items
    ]

    if not pantry_ingredient_names:
        messages.info(request, 'Your pantry is empty! Add some ingredients first.')
        return redirect('dashboard')
    
    recipes = MealDBService.search_by_pantry_items(pantry_ingredient_names)

    context = {
        'recipes': recipes,
        'pantry_count': len(pantry_ingredient_names),
        'pantry_items': pantry_ingredient_names[:10],  # Show first 10 ingredients used
    }
    return render(request, 'recipes/pantry_recipe_search.html', context)

@login_required
def save_external_recipe(request, meal_id):
    if request.method != 'POST':
        return redirect('browse_external_recipes')
    
    external_recipe = MealDBService.get_recipe_details(meal_id)

    if not external_recipe:
        messages.error(request, 'Recipe not found!')
        return redirect('browse_external_recipes')
    
    existing = Recipe.objects.filter(
        author=request.user,
        title=external_recipe['strMeal']
    ).exists()

    if existing:
        messages.info(request, 'You already saved this recipe!')
        return redirect('external_recipe_detail', meal_id=meal_id)
    
    ingredients_list = []
    for i in range(1, 21):
        ingredient = external_recipe.get(f'strIngredient{i}', '').strip()
        measure = external_recipe.get(f'strMeasure{i}', '').strip()

        if ingredient:
            if measure:
                ingredients_list.append(f"{measure} {ingredient}")
            else:
                ingredients_list.append(ingredient)
    
    ingredients_str = ", ".join(ingredients_list)
    

    recipe = Recipe.objects.create(
    author=request.user,
    title=external_recipe['strMeal'],
    description=external_recipe.get('strInstructions', '')[:200],  # cleaner description
    ingredents=ingredients_str,
    instructions=external_recipe.get('strInstructions', ''),
    meal_type='dinner',
    dietary_preferences='none',
    image_url=external_recipe.get('strMealThumb', ''),  # ✅ Save MealDB image here
)

    messages.success(request, f'Successfully saved "{external_recipe["strMeal"]}" to your recipes!')
    return redirect('recipe_detail', pk=recipe.pk)