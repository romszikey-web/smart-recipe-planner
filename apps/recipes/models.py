from django.db import models
from django.conf import settings

# Create your models here.
class Recipe(models.Model):
    MEAL_TYPES = [
        ('breakfast',  'Breakfast'),
        ('lunch', 'Lunch'),
        ('dinner', 'dinner'),
        ('snack', 'snack'),
    ]

    DIETARY_CHOICES = [
        ('vegan',  'Vegan'),
        ('vegetarian', 'Vegetarian'),
        ('glutten_free', 'Glutten-free'),
        ('none', 'No Preference'),
    ]

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recipes"
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    ingredents = models.TextField(help_text="List ingredents separeated by comma")
    instructions = models.TextField()

    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES)
    dietary_preferences = models.CharField(max_length=20, choices=DIETARY_CHOICES, default='none')

    cooking_time = models.PositiveIntegerField(help_text="Time in minutes", null=True, blank=True)
    servings = models.PositiveIntegerField(null=True, blank=True)

    image = models.ImageField(upload_to="recipe_images/", null=True, blank=True)
    image_url = models.URLField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title