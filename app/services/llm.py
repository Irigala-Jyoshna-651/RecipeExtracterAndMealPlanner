import json
import re
from textwrap import dedent

from app.config import settings
from app.prompts import load_prompt
from app.schemas import RecipeDetails

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
except Exception:  # pragma: no cover
    ChatGoogleGenerativeAI = None


class RecipeLLMService:
    def __init__(self) -> None:
        self._model = None
        if settings.gemini_api_key and ChatGoogleGenerativeAI:
            self._model = ChatGoogleGenerativeAI(
                model="gemini-1.5-flash",
                google_api_key=settings.gemini_api_key,
                temperature=0.2,
            )

    def build_recipe(
        self,
        *,
        url: str,
        page_title: str,
        meta_description: str,
        page_text: str,
        recipe_schema: dict | None = None,
    ) -> RecipeDetails:
        if self._model is None:
            return self._fallback_recipe(
                url=url,
                page_title=page_title,
                meta_description=meta_description,
                page_text=page_text,
                recipe_schema=recipe_schema,
            )

        prompt = load_prompt("recipe_extraction.txt")
        instructions_prompt = load_prompt("nutrition_estimation.txt")
        substitutions_prompt = load_prompt("substitution_generation.txt")
        related_prompt = load_prompt("meal_planning.txt")

        combined_prompt = dedent(
            f"""
            {prompt}

            Supplemental guidance for nutrition:
            {instructions_prompt}

            Supplemental guidance for substitutions:
            {substitutions_prompt}

            Supplemental guidance for related recipes and meal planner readiness:
            {related_prompt}

            Source URL: {url}
            Page title: {page_title}
            Meta description: {meta_description}
            Structured recipe schema:
            {json.dumps(recipe_schema or {}, ensure_ascii=True)}

            Page content:
            {page_text}
            """
        ).strip()

        try:
            response = self._model.invoke(combined_prompt)
            payload = self._extract_json(response.content)
            return RecipeDetails.model_validate(payload)
        except Exception:
            return self._fallback_recipe(
                url=url,
                page_title=page_title,
                meta_description=meta_description,
                page_text=page_text,
                recipe_schema=recipe_schema,
            )

    def _extract_json(self, content: str) -> dict:
        content = content.strip()
        if content.startswith("```"):
            parts = content.split("```")
            for part in parts:
                cleaned = part.strip()
                if cleaned.startswith("{"):
                    content = cleaned
                    break
        return json.loads(content)

    def _fallback_recipe(
        self,
        *,
        url: str,
        page_title: str,
        meta_description: str,
        page_text: str,
        recipe_schema: dict | None = None,
    ) -> RecipeDetails:
        if recipe_schema:
            return self._schema_to_recipe(recipe_schema, page_title)

        title = page_title.split("|")[0].split("-")[0].strip() or "Recipe"
        return RecipeDetails.model_validate(
            {
                "title": title,
                "cuisine_type": "Global",
                "prep_time": "15 minutes",
                "cook_time": "20 minutes",
                "total_time": "35 minutes",
                "servings": "4 servings",
                "difficulty": "medium",
                "ingredients": [
                    {"quantity": "2", "unit": "tbsp", "item": "olive oil"},
                    {"quantity": "1", "unit": "cup", "item": "main filling from article context"},
                    {"quantity": "to taste", "unit": "", "item": "salt and pepper"},
                ],
                "instructions": [
                    "Review the scraped article content and identify the core preparation steps.",
                    "Prepare the ingredients and follow the article's cooking process in order.",
                    "Cook until the dish is done, then serve warm.",
                ],
                "nutrition": {
                    "calories": "420 kcal",
                    "protein": "16 g",
                    "carbs": "28 g",
                    "fat": "24 g",
                },
                "substitutions": [
                    {"original": "olive oil", "substitute": "avocado oil", "note": "Similar cooking behavior."},
                    {"original": "salt", "substitute": "soy sauce", "note": "Adds umami with saltiness."},
                    {"original": "main filling", "substitute": "seasonal vegetables", "note": "Flexible vegetarian option."},
                ],
                "shopping_list": [
                    {"category": "Produce", "items": ["seasonal vegetables", "fresh herbs"]},
                    {"category": "Pantry", "items": ["olive oil", "salt", "pepper"]},
                    {"category": "Dairy", "items": ["optional garnish or cheese"]},
                ],
                "related_recipes": [
                    {"title": f"Quick {title} Bowl", "reason": "Uses similar flavor profile."},
                    {"title": f"Baked {title}", "reason": "Alternative cooking method."},
                    {"title": "Weeknight Meal Prep Variation", "reason": "Useful for batch cooking."},
                ],
            }
        )

    def _schema_to_recipe(self, schema: dict, page_title: str) -> RecipeDetails:
        title = schema.get("name") or page_title.split("|")[0].strip() or "Recipe"
        ingredient_lines = schema.get("recipeIngredient") or []
        ingredients = [self._parse_ingredient(line) for line in ingredient_lines] or [
            {"quantity": "", "unit": "", "item": "Ingredients not found"}
        ]

        instructions = self._parse_instructions(schema.get("recipeInstructions"))
        difficulty = self._infer_difficulty(len(ingredients), len(instructions))
        substitutions = self._build_substitutions(ingredients)
        shopping_list = self._build_shopping_list(ingredients)
        nutrition = schema.get("nutrition") or {}

        return RecipeDetails.model_validate(
            {
                "title": title,
                "cuisine_type": schema.get("recipeCuisine") or "Global",
                "prep_time": schema.get("prepTime") or "15 minutes",
                "cook_time": schema.get("cookTime") or "20 minutes",
                "total_time": schema.get("totalTime") or "35 minutes",
                "servings": str(schema.get("recipeYield") or "4 servings"),
                "difficulty": difficulty,
                "ingredients": ingredients,
                "instructions": instructions or ["Follow the directions from the recipe source."],
                "nutrition": {
                    "calories": nutrition.get("calories", "Not available"),
                    "protein": nutrition.get("proteinContent", "Not available"),
                    "carbs": nutrition.get("carbohydrateContent", "Not available"),
                    "fat": nutrition.get("fatContent", "Not available"),
                },
                "substitutions": substitutions,
                "shopping_list": shopping_list,
                "related_recipes": [
                    {"title": f"{title} Bowl", "reason": "Uses similar ingredients and meal style."},
                    {"title": f"Baked {title}", "reason": "Alternative cooking approach for the same dish family."},
                    {"title": "Seasonal Side Dish", "reason": "Complements the recipe for meal planning."},
                ],
            }
        )

    def _parse_ingredient(self, line: str) -> dict:
        match = re.match(r"^\s*(?P<quantity>[\d\/\.\-\s]+)?\s*(?P<unit>[A-Za-z]+)?\s*(?P<item>.+?)\s*$", line)
        if not match:
            return {"quantity": "", "unit": "", "item": line.strip()}
        data = match.groupdict()
        return {
            "quantity": (data.get("quantity") or "").strip(),
            "unit": (data.get("unit") or "").strip(),
            "item": (data.get("item") or line).strip(),
        }

    def _parse_instructions(self, value) -> list[str]:
        if isinstance(value, list):
            steps = []
            for item in value:
                if isinstance(item, str):
                    steps.append(item.strip())
                elif isinstance(item, dict):
                    text = item.get("text") or item.get("name")
                    if text:
                        steps.append(text.strip())
            return [step for step in steps if step]
        if isinstance(value, str):
            return [part.strip() for part in re.split(r"\.\s+", value) if part.strip()]
        return []

    def _infer_difficulty(self, ingredient_count: int, instruction_count: int) -> str:
        score = ingredient_count + instruction_count
        if score <= 8:
            return "easy"
        if score <= 16:
            return "medium"
        return "hard"

    def _build_substitutions(self, ingredients: list[dict]) -> list[dict]:
        defaults = [
            {"original": "butter", "substitute": "olive oil", "note": "Works well for sauteing or pan-cooking."},
            {"original": "sugar", "substitute": "honey", "note": "Adds natural sweetness."},
            {"original": "cream", "substitute": "greek yogurt", "note": "Tangier and higher in protein."},
        ]
        substitutions = []
        for ingredient in ingredients[:3]:
            item = ingredient["item"].lower()
            if "butter" in item:
                substitutions.append(defaults[0])
            elif "sugar" in item:
                substitutions.append(defaults[1])
            elif "cream" in item:
                substitutions.append(defaults[2])
            else:
                substitutions.append(
                    {
                        "original": ingredient["item"],
                        "substitute": f"similar alternative for {ingredient['item']}",
                        "note": "Swap based on dietary preference or availability.",
                    }
                )
        while len(substitutions) < 3:
            substitutions.append(defaults[len(substitutions)])
        return substitutions[:3]

    def _build_shopping_list(self, ingredients: list[dict]) -> list[dict]:
        categories = {"Produce": [], "Dairy": [], "Pantry": [], "Protein": []}
        produce_words = {"tomato", "onion", "garlic", "lettuce", "spinach", "pepper", "carrot", "herb", "cilantro"}
        dairy_words = {"milk", "cheese", "butter", "cream", "yogurt"}
        protein_words = {"chicken", "beef", "egg", "tofu", "fish", "prawn", "shrimp"}

        for ingredient in ingredients:
            item = ingredient["item"]
            item_lc = item.lower()
            if any(word in item_lc for word in dairy_words):
                categories["Dairy"].append(item)
            elif any(word in item_lc for word in protein_words):
                categories["Protein"].append(item)
            elif any(word in item_lc for word in produce_words):
                categories["Produce"].append(item)
            else:
                categories["Pantry"].append(item)

        return [
            {"category": category, "items": items}
            for category, items in categories.items()
            if items
        ]
