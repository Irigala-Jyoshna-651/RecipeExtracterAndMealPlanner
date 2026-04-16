from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


Difficulty = Literal["easy", "medium", "hard"]


class ExtractRequest(BaseModel):
    url: HttpUrl
    force_refresh: bool = False


class Ingredient(BaseModel):
    quantity: str = ""
    unit: str = ""
    item: str


class Nutrition(BaseModel):
    calories: str = ""
    protein: str = ""
    carbs: str = ""
    fat: str = ""


class Substitution(BaseModel):
    original: str
    substitute: str
    note: str = ""


class ShoppingCategory(BaseModel):
    category: str
    items: list[str]


class RecipeSuggestion(BaseModel):
    title: str
    reason: str


class RecipeDetails(BaseModel):
    title: str
    cuisine_type: str
    prep_time: str
    cook_time: str
    total_time: str
    servings: str
    difficulty: Difficulty
    ingredients: list[Ingredient]
    instructions: list[str]
    nutrition: Nutrition
    substitutions: list[Substitution]
    shopping_list: list[ShoppingCategory]
    related_recipes: list[RecipeSuggestion]


class RecipeResponse(BaseModel):
    id: int
    url: str
    recipe: RecipeDetails
    extracted_at: datetime
    cached: bool = False
    source_preview: str = ""


class HistoryItem(BaseModel):
    id: int
    title: str
    cuisine: str
    difficulty: Difficulty
    extracted_at: datetime
    url: str


class HistoryResponse(BaseModel):
    items: list[HistoryItem]


class MealPlannerRequest(BaseModel):
    recipe_ids: list[int] = Field(min_length=3, max_length=5)


class MealPlannerResponse(BaseModel):
    selected_recipe_ids: list[int]
    combined_shopping_list: list[ShoppingCategory]
