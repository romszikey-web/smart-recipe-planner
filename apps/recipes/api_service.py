import requests
from django.core.cache import cache
from typing import List, Dict, Optional

class MealDBService:
    BASE_URL = "https://www.themealdb.com/api/json/v1/1"

    @staticmethod
    def search_by_name(query: str) -> List[Dict]:
        cache_key = f"mealdb_search_{query}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            response = requests.get(
                f"{MealDBService.BASE_URL}/search.php",
                params={'s': query},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            meals = data.get('meals', []) or []

            cache.set(cache_key, meals, 3600)

            return meals
        
        except requests.RequestException as e:
            print(f"API Error: {e}")
            return []
        
    @staticmethod
    def search_by_ingredient(ingredient: str) -> List[Dict]:
        cache_key = f"mealdb_ingredient_{ingredient}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            response = requests.get(
                f"{MealDBService.BASE_URL}/filter.php",
                params={'i': ingredient},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            meals = data.get('meals', []) or []
            cache.set(cache_key, meals, 3600)

            return meals
        except requests.RequestException as e:
            print(f"API Error: {e}")
            return []
        
    @staticmethod
    def get_recipe_details(meal_id: str) -> Optional[Dict]:
        cache_key = f"mealdb_detail_{meal_id}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            response = requests.get(
                f"{MealDBService.BASE_URL}/lookup.php",
                params={'i': meal_id},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            meals = data.get('meals', [])
            meal = meals[0] if meals else None

            if meal:
                cache.set(cache_key, meal, 7200)

            return meal
        
        except requests.RequestException as e:
            print(f"API Error: {e}")
            return None
        
    @staticmethod
    def search_by_pantry_items(pantry_ingredients: List[str], max_results: int = 20):
        all_recipes = []
        recipe_ids_seen = set()

        for ingredient in pantry_ingredients[:5]:
            recipes = MealDBService.search_by_ingredient(ingredient)

            for recipe in recipes:
                recipe_id = recipe.get('idMeal')
                if recipe_id and recipe_id not in recipe_ids_seen:
                    recipe_ids_seen.add(recipe_id)
                    all_recipes.append(recipe)

                    if len(all_recipes) >= max_results:
                        return all_recipes
        return all_recipes
    
    @staticmethod
    def get_categories() -> List[Dict]:
        """
        Get all recipe categories
        """
        cache_key = "mealdb_categories"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            response = requests.get(
                "https://www.themealdb.com/api/json/v1/1/categories.php",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            categories = data.get('categories', [])
            
            if categories:
                cache.set(cache_key, categories, 86400)  # Cache for 24 hours
            
            return categories
            
        except requests.RequestException as e:
            print(f"API Error: {e}")
            return []
        
    @staticmethod
    def filter_by_category(category: str) -> List[Dict]:
        cache_key = f"mealdb_category_{category}"
        cached_result = cache.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            response = requests.get(
                f"{MealDBService.BASE_URL}/filter.php",
                params={'c': category},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            meals = data.get('meals', []) or []
            cache.set(cache_key, meals, 3600)
            
            return meals
            
        except requests.RequestException as e:
            print(f"API Error: {e}")
            return []