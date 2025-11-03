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
            data = response.jsona()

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