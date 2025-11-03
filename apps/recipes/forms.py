from django import forms
from .models import Recipe

class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = [
            'title',
            'description',
            'ingredents',
            'instructions',
            'meal_type',
            'dietary_preferences',
            'cooking_time',
            'servings',
            'image'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter recipe title'
            }),
            'discription': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Brief description of your recipe',
                'rows': 3
            }),
            'ingredents': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 2 cups flour, 1 tsp salt, 3 eggs',
                'rows': 5
            }),
            'instructions': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Step-by-step cooking instructions',
                'rows': 6
            }),
            'meal_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'dietary_preferences': forms.Select(attrs={
                'class': 'form-control'
            }),
            'cooking_time': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Time in minutes',
                'min': '1'
            }),
            'servings': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Number of servings',
                'min': '1'
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
        }
        labels = {
            'ingredents': 'Ingredients',
            'cooking_time': 'Cooking Time (minutes)',
            'dietary_preferences': 'Dietary Preference',
        }
        help_texts = {
            'ingredents': 'List all ingredients separated by commas',
            'cooking_time': 'Estimated time to prepare this recipe',
        }
    def clean_title(self):
        title = self.cleaned_data.get('title')
        if len(title) < 3:
            raise forms.ValidationError('Title must be at least 3 characters long.')
        return title

    def clean_cooking_time(self):
        cooking_time = self.cleaned_data.get('cooking_time')
        if cooking_time and cooking_time > 1440:  # 24 hours
            raise forms.ValidationError('Cooking time seems unreasonably long. Please check.')
        return cooking_time

    def clean_servings(self):
        servings = self.cleaned_data.get('servings')
        if servings and servings > 100:
            raise forms.ValidationError('Number of servings seems too high. Please verify.')
        return servings