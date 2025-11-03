from django import forms
from django.utils import timezone
from datetime import timedelta
from .models import (
    PantryItem, Ingredient, IngredientCategory, 
    ShoppingList, ShoppingListItem
)

class PantryItemForm(forms.ModelForm):
    ingredient = forms.ModelChoiceField(
        queryset=Ingredient.objects.all(),
        required=False,  # 👈 this is the key change
        widget=forms.Select(attrs={
            'class': 'form-control',
        }),
        help_text="Select an ingredient from the list"
    )

    new_ingredient_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Or enter a new ingredient name'
        }),
        help_text="If ingredient not in list, enter new name here"
    )
    
    new_ingredient_category = forms.ModelChoiceField(
        queryset=IngredientCategory.objects.all(),
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        help_text="Category for new ingredient"
    )

    class Meta:
        model = PantryItem
        fields = [
            'ingredient', 'quantity', 'unit', 'location', 'purchase_date', 'expiration_date',
            'minimum_quantity', 'notes'
        ]
        widgets = {
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
                'placeholder': 'e.g., 2.5'
            }),
            'unit': forms.Select(attrs={
                'class': 'form-control'
            }),
            'location': forms.Select(attrs={
                'class': 'form-control'
            }),
            'purchase_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'expiration_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'minimum_quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
                'placeholder': 'Alert when below this amount'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes (brand, store, etc.)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.initial['purchase_date'] = timezone.now().date()

    def clean(self):
        cleaned_data = super().clean()
        ingredient = cleaned_data.get('ingredient')
        new_ingredient_name = cleaned_data.get('new_ingredient_name')
        new_ingredient_category = cleaned_data.get('new_ingredient_category')

        if new_ingredient_name and not ingredient:
            ingredient, created = Ingredient.objects.get_or_create(
                name=new_ingredient_name.strip(),
                defaults={
                    'category': new_ingredient_category,
                    'default_unit': cleaned_data.get('unit', 'unit')
                }
            )
            cleaned_data['ingredient'] = ingredient
        elif not ingredient and not new_ingredient_name:
            raise forms.ValidationError("Please select an ingredient or enter a new one")
        
        expiration_date = cleaned_data.get('expiration_date')
        purchase_date = cleaned_data.get('purchase_date')

        if expiration_date and purchase_date:
            if expiration_date < purchase_date:
                raise forms.ValidationError("Expiration date cannot be before purchase date.")
            
        return cleaned_data
    
class QuickPantryItemForm(forms.ModelForm):
    class Meta:
        model = PantryItem
        fields = ['ingredient', 'quantity', 'unit', 'expiration_date']
        widgets = {
            'ingredient': forms.Select(attrs={
                'class': 'form-control form-control-sm'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control form-control-sm',
                'min': '0',
                'step': '0.01'
            }),
            'unit': forms.Select(attrs={
                'class': 'form-control form-control-sm'
            }),
            'expiration_date': forms.DateInput(attrs={
                'class': 'form-control form-control-sm',
                'type': 'date'
            }),
        }

class IngredientForm(forms.ModelForm):
    """Form for creating/editing ingredients"""
    
    class Meta:
        model = Ingredient
        fields = ['name', 'category', 'default_unit', 'typical_shelf_life_days']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Chicken Breast'
            }),
            'category': forms.Select(attrs={
                'class': 'form-control'
            }),
            'default_unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., lbs, grams, cups'
            }),
            'typical_shelf_life_days': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Days until typically expires'
            }),
        }

class IngredientCategoryForm(forms.ModelForm):
    """Form for creating/editing ingredient categories"""
    
    class Meta:
        model = IngredientCategory
        fields = ['name', 'icon']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Dairy, Produce, Meat'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Font Awesome icon class (e.g., fa-cheese)'
            }),
        }


class ShoppingListForm(forms.ModelForm):
    """Form for creating/editing shopping lists"""
    
    class Meta:
        model = ShoppingList
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Weekly Groceries, Party Shopping'
            }),
        }

class ShoppingListItemForm(forms.ModelForm):
    custom_item_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Or enter custom item name'
        }),
        help_text="For items not in the ingredient list"
    )

    class Meta:
        model = ShoppingListItem
        fields = ['ingredient', 'custom_item_name', 'quantity', 'unit', 'notes']
        widgets = {
            'ingredient': forms.Select(attrs={
                'class': 'form-control'
            }),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
                'value': '1'
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., lbs, cups, pieces'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Brand, store location, etc.'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        ingredient = cleaned_data.get('ingredient')
        custom_item_name = cleaned_data.get('custom_item_name')
        
        if not ingredient and not custom_item_name:
            raise forms.ValidationError("Please select an ingredient or enter a custom item name.")
        
        return cleaned_data
    
class UsePantryItemForm(forms.Form):
    """Form for using/consuming pantry items"""
    
    quantity = forms.DecimalField(
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'placeholder': 'Amount to use'
        })
    )

    recipe = forms.ModelChoiceField(
        queryset=None,  # Will be set in __init__
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        help_text="Optional: Recipe this is being used for"
    )

    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Optional notes'
        })
    )

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            from recipes.models import Recipe
            self.fields['recipe'].queryset = Recipe.objects.filter(author=user)