from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta
from .models import (
    PantryItem, Ingredient, IngredientCategory, 
    ShoppingList, ShoppingListItem, PantryHistory
)
from .forms import PantryItemForm, ShoppingListForm, ShoppingListItemForm
from apps.recipes.models import Recipe 


@login_required
def pantry_dashboard(request):
    """Main pantry dashboard view"""
    pantry_items = PantryItem.objects.filter(user=request.user)
    
    # Get filter parameters
    category = request.GET.get('category', '')
    location = request.GET.get('location', '')
    search = request.GET.get('search', '')
    status = request.GET.get('status', '')
    
    # Apply filters
    if category:
        pantry_items = pantry_items.filter(ingredient__category__id=category)
    
    if location:
        pantry_items = pantry_items.filter(location=location)
    
    if search:
        pantry_items = pantry_items.filter(
            Q(ingredient__name__icontains=search) |
            Q(notes__icontains=search)
        )
    
    if status == 'expiring':
        expiring_date = timezone.now().date() + timedelta(days=7)
        pantry_items = pantry_items.filter(
            expiration_date__lte=expiring_date,
            expiration_date__gte=timezone.now().date()
        )
    elif status == 'expired':
        pantry_items = pantry_items.filter(expiration_date__lt=timezone.now().date())
    elif status == 'low_stock':
        pantry_items = [item for item in pantry_items if item.is_low_stock]
    
    # Statistics
    total_items = len(pantry_items)
    expired_count = sum(1 for item in pantry_items if item.is_expired)
    expiring_soon_count = sum(1 for item in pantry_items if item.is_expiring_soon)
    low_stock_count = sum(1 for item in pantry_items if item.is_low_stock)
    
    # Get categories for filter
    categories = IngredientCategory.objects.all()
    
    context = {
        'pantry_items': pantry_items,
        'total_items': total_items,
        'expired_count': expired_count,
        'expiring_soon_count': expiring_soon_count,
        'low_stock_count': low_stock_count,
        'categories': categories,
        'locations': PantryItem.LOCATION_CHOICES,
        'selected_category': category,
        'selected_location': location,
        'search_query': search,
        'status': status,
    }
    return render(request, 'pantry/dashboard.html', context)


@login_required
def pantry_item_add(request):
    """Add new item to pantry"""
    if request.method == 'POST':
        form = PantryItemForm(request.POST)
        if form.is_valid():
            ingredient = form.cleaned_data['ingredient']
            expiration_date = form.cleaned_data.get('expiration_date')

            # Check if this item already exists for this user
            existing_item = PantryItem.objects.filter(
                user=request.user,
                ingredient=ingredient,
                expiration_date=expiration_date
            ).first()

            if existing_item:
                # If you want to MERGE (increase quantity) instead of blocking duplicates:
                existing_item.quantity += form.cleaned_data['quantity']
                existing_item.save()

                messages.info(request, f"{ingredient.name} already existed — quantity updated instead.")
                return redirect('dashboard')

                # OR — if you want to *block duplicates* instead of merging:
                # messages.warning(request, f"{ingredient.name} with that expiration date already exists in your pantry.")
                # return redirect('dashboard')

            # Create a new pantry item
            pantry_item = form.save(commit=False)
            pantry_item.user = request.user
            pantry_item.save()

            # Log to history
            PantryHistory.objects.create(
                user=request.user,
                ingredient=pantry_item.ingredient,
                action='add',
                quantity=pantry_item.quantity,
                unit=pantry_item.unit,
                notes=f"Added to {pantry_item.location}"
            )

            messages.success(request, f'{pantry_item.ingredient.name} added to pantry!')
            return redirect('dashboard')
    else:
        form = PantryItemForm()
    
    context = {
        'form': form,
        'title': 'Add Pantry Item'
    }
    return render(request, 'pantry/pantry_item_form.html', context)


@login_required
def pantry_item_edit(request, pk):
    """Edit existing pantry item"""
    pantry_item = get_object_or_404(PantryItem, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = PantryItemForm(request.POST, instance=pantry_item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pantry item updated successfully!')
            return redirect('dashboard')
    else:
        form = PantryItemForm(instance=pantry_item)
    
    context = {
        'form': form,
        'pantry_item': pantry_item,
        'title': 'Edit Pantry Item'
    }
    return render(request, 'pantry/pantry_item_form.html', context)


@login_required
def pantry_item_delete(request, pk):
    """Delete pantry item"""
    pantry_item = get_object_or_404(PantryItem, pk=pk, user=request.user)
    
    if request.method == 'POST':
        ingredient_name = pantry_item.ingredient.name
        
        # Log to history
        PantryHistory.objects.create(
            user=request.user,
            ingredient=pantry_item.ingredient,
            action='remove',
            quantity=pantry_item.quantity,
            unit=pantry_item.unit,
            notes="Manually removed from pantry"
        )
        
        pantry_item.delete()
        messages.success(request, f'{ingredient_name} removed from pantry!')
        return redirect('dashboard')
    
    context = {
        'pantry_item': pantry_item
    }
    return render(request, 'pantry/pantry_item_confirm_delete.html', context)


from decimal import Decimal, InvalidOperation

@login_required
def pantry_item_use(request, pk):
    """Use/consume quantity from pantry item"""
    pantry_item = get_object_or_404(PantryItem, pk=pk, user=request.user)

    if request.method == 'POST':
        try:
            use_quantity = Decimal(request.POST.get('quantity', '0'))
        except InvalidOperation:
            messages.error(request, 'Invalid quantity value!')
            return redirect('dashboard')

        recipe_id = request.POST.get('recipe_id', None)

        if use_quantity > 0 and use_quantity <= pantry_item.quantity:
            pantry_item.quantity -= use_quantity

            # If quantity becomes 0 → delete
            if pantry_item.quantity == 0:
                ingredient_name = pantry_item.ingredient.name
                pantry_item.delete()
                messages.success(request, f'Used all of {ingredient_name}!')
            else:
                pantry_item.save()
                messages.success(
                    request,
                    f'Used {use_quantity} {pantry_item.unit} of {pantry_item.ingredient.name}'
                )

            # Log to history
            recipe = Recipe.objects.filter(id=recipe_id).first() if recipe_id else None
            PantryHistory.objects.create(
                user=request.user,
                ingredient=pantry_item.ingredient,
                action='use',
                quantity=use_quantity,
                unit=pantry_item.unit,
                recipe=recipe
            )
        else:
            messages.error(request, 'Invalid quantity!')

    return redirect('dashboard')


@login_required
def recipes_from_pantry(request):
    """Find recipes that can be made with pantry ingredients"""
    # Get all user's pantry items
    pantry_ingredients = PantryItem.objects.filter(
        user=request.user
    ).values_list('ingredient__name', flat=True)
    
    pantry_ingredient_set = set(ing.lower() for ing in pantry_ingredients)
    
    # Get all recipes
    all_recipes = Recipe.objects.all()
    
    # Calculate match percentage for each recipe
    recipe_matches = []
    for recipe in all_recipes:
        recipe_ingredients = [
            ing.strip().lower() 
            for ing in recipe.ingredents.split(',')
        ]
        
        if not recipe_ingredients:
            continue
        
        # Count matching ingredients
        matching = sum(
            1 for ing in recipe_ingredients 
            if any(pantry_ing in ing or ing in pantry_ing for pantry_ing in pantry_ingredient_set)
        )
        
        match_percentage = (matching / len(recipe_ingredients)) * 100
        
        # Get missing ingredients
        missing = [
            ing for ing in recipe_ingredients
            if not any(pantry_ing in ing or ing in pantry_ing for pantry_ing in pantry_ingredient_set)
        ]
        
        recipe_matches.append({
            'recipe': recipe,
            'match_percentage': round(match_percentage, 1),
            'matching_count': matching,
            'total_count': len(recipe_ingredients),
            'missing_ingredients': missing,
            'can_make': match_percentage == 100
        })
    
    # Sort by match percentage
    recipe_matches.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    # Filter options
    min_match = int(request.GET.get('min_match', 0))
    if min_match:
        recipe_matches = [r for r in recipe_matches if r['match_percentage'] >= min_match]
    
    context = {
        'recipe_matches': recipe_matches,
        'pantry_count': len(pantry_ingredient_set),
        'match': min_match
    }
    return render(request, 'pantry/recipes_from_pantry.html', context)


@login_required
def shopping_list_view(request):
    """View active shopping list"""
    shopping_list, created = ShoppingList.objects.get_or_create(
        user=request.user,
        is_completed=False,
        defaults={'name': 'My Shopping List'}
    )
    
    items = shopping_list.items.all()
    total_count = items.count()
    purchased_count = items.filter(is_purchased=True).count()
    
    # Calculate percentage
    if total_count > 0:
        completion_percentage = round((purchased_count / total_count) * 100)
    else:
        completion_percentage = 0
    
    context = {
        'shopping_list': shopping_list,
        'items': items,
        'purchased_count': purchased_count,
        'total_count': total_count,
        'completion_percentage': completion_percentage,
        'to_buy_count': total_count - purchased_count,
    }
    return render(request, 'pantry/shopping_list.html', context)


@login_required
def shopping_list_add_item(request):
    """Add item to shopping list"""
    shopping_list, created = ShoppingList.objects.get_or_create(
        user=request.user,
        is_completed=False,
        defaults={'name': 'My Shopping List'}
    )
    
    if request.method == 'POST':
        form = ShoppingListItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.shopping_list = shopping_list
            item.save()
            messages.success(request, 'Item added to shopping list!')
            return redirect('shopping_list')
    else:
        form = ShoppingListItemForm()
    
    context = {
        'form': form,
        'title': 'Add Shopping Item'
    }
    return render(request, 'pantry/shopping_item_form.html', context)


@login_required
def shopping_list_toggle_item(request, pk):
    """Toggle purchased status of shopping list item"""
    item = get_object_or_404(ShoppingListItem, pk=pk, shopping_list__user=request.user)
    item.is_purchased = not item.is_purchased
    item.save()
    return redirect('shopping_list')


@login_required
def shopping_list_delete_item(request, pk):
    """Delete item from shopping list"""
    item = get_object_or_404(ShoppingListItem, pk=pk, shopping_list__user=request.user)
    item.delete()
    messages.success(request, 'Item removed from shopping list!')
    return redirect('shopping_list')


@login_required
def add_missing_to_shopping_list(request, recipe_id):
    """Add missing ingredients from a recipe to shopping list"""
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    
    # Get user's pantry
    pantry_ingredients = PantryItem.objects.filter(
        user=request.user
    ).values_list('ingredient__name', flat=True)
    
    pantry_set = set(ing.lower() for ing in pantry_ingredients)
    
    # Get recipe ingredients
    recipe_ingredients = [
        ing.strip() 
        for ing in recipe.ingredents.split(',')
    ]
    
    # Find missing ingredients
    shopping_list, created = ShoppingList.objects.get_or_create(
        user=request.user,
        is_completed=False,
        defaults={'name': 'My Shopping List'}
    )
    
    added_count = 0
    for ing_name in recipe_ingredients:
        if not any(pantry_ing in ing_name.lower() or ing_name.lower() in pantry_ing for pantry_ing in pantry_set):
            # Try to find ingredient in database
            ingredient = Ingredient.objects.filter(name__iexact=ing_name).first()
            
            # Check if already in shopping list
            if ingredient:
                exists = ShoppingListItem.objects.filter(
                    shopping_list=shopping_list,
                    ingredient=ingredient
                ).exists()
            else:
                exists = ShoppingListItem.objects.filter(
                    shopping_list=shopping_list,
                    custom_item_name=ing_name
                ).exists()
            
            if not exists:
                ShoppingListItem.objects.create(
                    shopping_list=shopping_list,
                    ingredient=ingredient,
                    custom_item_name=ing_name if not ingredient else '',
                    quantity=1,
                    unit='unit',
                    recipe=recipe
                )
                added_count += 1
    
    if added_count > 0:
        messages.success(request, f'Added {added_count} missing ingredients to shopping list!')
    else:
        messages.info(request, 'All ingredients are already in your pantry or shopping list!')
    
    return redirect('shopping_list')