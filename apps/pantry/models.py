from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta

# Create your models here.
class IngredientCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Font Awesome icon class")

    class Meta:
        verbose_name_plural = "Ingredient Categories"
        ordering = ['name']

    def __str__(self):
        return self.name
    
class Ingredient(models.Model):
    name = models.CharField(max_length=200, unique=True)
    category = models.ForeignKey(
        IngredientCategory,
        on_delete=models.SET_NULL,
        null = True,
        blank=True,
        related_name='ingredients'
    )
    default_unit = models.CharField(
        max_length=50,
        default='unit',
        help_text="Default measurement unit (e.g., grams, cups, pieces)"
    )
    typical_shelf_life_days = models.PositiveBigIntegerField(
        null=True,
        blank=True,
        help_text="Typical shelf life in days"
    )
    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
    
class PantryItem(models.Model):
    """User's pantry inventory"""
    UNIT_CHOICES = [
        # Weight
        ('grams', 'Grams (g)'),
        ('kg', 'Kilograms (kg)'),
        ('oz', 'Ounces (oz)'),
        ('lb', 'Pounds (lb)'),
        # Volume
        ('ml', 'Milliliters (ml)'),
        ('l', 'Liters (L)'),
        ('cup', 'Cups'),
        ('tbsp', 'Tablespoons'),
        ('tsp', 'Teaspoons'),
        ('fl_oz', 'Fluid Ounces'),
        # Count
        ('unit', 'Unit(s)'),
        ('piece', 'Piece(s)'),
        ('can', 'Can(s)'),
        ('jar', 'Jar(s)'),
        ('packet', 'Packet(s)'),
        ('bunch', 'Bunch(es)'),
    ]
    
    LOCATION_CHOICES = [
        ('pantry', 'Pantry'),
        ('fridge', 'Refrigerator'),
        ('freezer', 'Freezer'),
        ('spice_rack', 'Spice Rack'),
        ('cabinet', 'Cabinet'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pantry_items'
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name='pantry_items'
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Amount of ingredient"
    )
    unit = models.CharField(
        max_length=20,
        choices=UNIT_CHOICES,
        default='unit'
    )
    location = models.CharField(
        max_length=20,
        choices=LOCATION_CHOICES,
        default='pantry'
    )
    purchase_date = models.DateField(default=timezone.now)
    expiration_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True, help_text="Additional notes about this item")

    minimum_quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Alert when quantity falls below this level"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['expiration_date', 'ingredient__name']
        unique_together = ['user', 'ingredient', 'expiration_date']

    def __str__(self):
        return f"{self.user.first_name}'s {self.ingredient.name} - {self.quantity}--{self.unit}"
        
    @property
    def is_expired(self):
        if self.expiration_date:
            return self.expiration_date < timezone.now().date()
        return False
    
    @property
    def is_expiring_soon(self):
        if self.expiration_date:
            days_until_expiry = (self.expiration_date - timezone.now().date()).days
            return 0 <= days_until_expiry <= 7
        return False
    
    @property
    def is_low_stock(self):
        if self.minimum_quantity:
            return self.quantity <= self.minimum_quantity
        return False
    
    @property
    def days_until_expiry(self):
        if self.expiration_date:
            return(self.expiration_date - timezone.now().date()).days
        return None

    @property
    def days_since_expiry(self):
        if self.expiration_date and self.is_expired:
            return abs((self.expiration_date - timezone.now().date()).days)
        return None 
    
    def use_quantity(self, amount):
        if amount <= self.quantity:
            self.quantity -= amount
            self.save()
            return True
        return False
    
class ShoppingList(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='shopping_lists'
    )
    name = models.CharField(max_length=200, default="My Shopping List")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self): 
        return f"{self.user.first_name}'s {self.name}"

class ShoppingListItem(models.Model):
    shopping_list = models.ForeignKey(
        ShoppingList,
        on_delete=models.CASCADE,
        related_name = 'items'
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    custom_item_name = models.CharField(
        max_length=200,
        blank=True,
        help_text="for items not in ingredient database" 
    )
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=20, default='unit')
    is_purchased = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    recipe = models.ForeignKey(
        'recipes.Recipe',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Recipe this ingredient is need for"
    )
    class Meta:
        ordering = ['is_purchased', 'ingredient__name']

    def __str__(self):
        item_name = self.ingredient.name if self.ingredient else self.custom_item_name
        return f"{self.quantity} {self.unit} of {item_name}"
    
    @property
    def display_name(self):
        return self.ingredient.name if self.ingredient else self.custom_item_name
    
class PantryHistory(models.Model):
    ACTION_CHOICES = [
        ('add', 'Added'),
        ('use', 'Used'),
        ('remove', 'Removed'),
        ('expire', 'Expired'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='pantry_history'
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE
    )
    action = models.CharField(max_length=10, choices=ACTION_CHOICES)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=20)
    recipe = models.ForeignKey(
        'recipes.Recipe',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Recipe that used this ingredient"
    )
    notes = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Pantry Histories"

    def __str__(self):
        return f"{self.user.first_name} {self.action} {self.quantity}{self.unit} {self.ingredient.name}"