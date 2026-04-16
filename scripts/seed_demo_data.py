import sys
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import Base, SessionLocal, engine
from app.models import RecipeRecord


DEMO_RECIPES = [
    {
        "url": "https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/",
        "title": "Grilled Cheese Sandwich",
        "cuisine": "American",
        "difficulty": "easy",
        "recipe_payload": {
            "title": "Grilled Cheese Sandwich",
            "cuisine_type": "American",
            "prep_time": "5 minutes",
            "cook_time": "10 minutes",
            "total_time": "15 minutes",
            "servings": "1 sandwich",
            "difficulty": "easy",
            "ingredients": [
                {"quantity": "2", "unit": "slices", "item": "white bread"},
                {"quantity": "2", "unit": "slices", "item": "cheddar cheese"},
                {"quantity": "1", "unit": "tbsp", "item": "butter"}
            ],
            "instructions": [
                "Butter the outside of the bread.",
                "Place cheese between slices.",
                "Cook in a skillet until crisp and melted."
            ],
            "nutrition": {"calories": "420 kcal", "protein": "15 g", "carbs": "28 g", "fat": "27 g"},
            "substitutions": [
                {"original": "butter", "substitute": "olive oil", "note": "Lighter pan-grilling option."},
                {"original": "cheddar cheese", "substitute": "mozzarella", "note": "Milder melt."},
                {"original": "white bread", "substitute": "sourdough", "note": "Adds crunch."}
            ],
            "shopping_list": [
                {"category": "Dairy", "items": ["cheddar cheese", "butter"]},
                {"category": "Pantry", "items": ["white bread"]}
            ],
            "related_recipes": [
                {"title": "Tomato Soup", "reason": "Classic pairing."},
                {"title": "Ham and Cheese Toastie", "reason": "Protein-rich variation."},
                {"title": "Avocado Melt", "reason": "Creamy vegetarian alternative."}
            ]
        }
    },
    {
        "url": "https://www.simplyrecipes.com/recipes/spaghetti_alla_carbonara/",
        "title": "Spaghetti alla Carbonara",
        "cuisine": "Italian",
        "difficulty": "medium",
        "recipe_payload": {
            "title": "Spaghetti alla Carbonara",
            "cuisine_type": "Italian",
            "prep_time": "15 minutes",
            "cook_time": "20 minutes",
            "total_time": "35 minutes",
            "servings": "4 servings",
            "difficulty": "medium",
            "ingredients": [
                {"quantity": "12", "unit": "oz", "item": "spaghetti"},
                {"quantity": "4", "unit": "oz", "item": "guanciale or pancetta"},
                {"quantity": "2", "unit": "", "item": "eggs"},
                {"quantity": "1", "unit": "cup", "item": "pecorino romano cheese"}
            ],
            "instructions": [
                "Cook spaghetti until al dente.",
                "Render the pork until crisp.",
                "Whisk eggs, cheese, and pepper.",
                "Toss everything together off heat with pasta water."
            ],
            "nutrition": {"calories": "640 kcal", "protein": "28 g", "carbs": "58 g", "fat": "31 g"},
            "substitutions": [
                {"original": "guanciale", "substitute": "pancetta", "note": "Closest accessible alternative."},
                {"original": "pecorino romano", "substitute": "parmesan", "note": "Slightly milder."},
                {"original": "spaghetti", "substitute": "bucatini", "note": "Traditional alternative."}
            ],
            "shopping_list": [
                {"category": "Pantry", "items": ["spaghetti", "black pepper", "salt"]},
                {"category": "Protein", "items": ["guanciale or pancetta", "eggs"]},
                {"category": "Dairy", "items": ["pecorino romano cheese"]}
            ],
            "related_recipes": [
                {"title": "Cacio e Pepe", "reason": "Similar Roman pasta profile."},
                {"title": "Amatriciana", "reason": "Overlapping ingredients."},
                {"title": "Garlic Bread", "reason": "Good side for pasta night."}
            ]
        }
    },
    {
        "url": "https://example.com/chana-masala",
        "title": "Chana Masala",
        "cuisine": "Indian",
        "difficulty": "medium",
        "recipe_payload": {
            "title": "Chana Masala",
            "cuisine_type": "Indian",
            "prep_time": "15 minutes",
            "cook_time": "30 minutes",
            "total_time": "45 minutes",
            "servings": "4 servings",
            "difficulty": "medium",
            "ingredients": [
                {"quantity": "2", "unit": "cups", "item": "chickpeas"},
                {"quantity": "1", "unit": "cup", "item": "tomatoes"},
                {"quantity": "1", "unit": "", "item": "onion"},
                {"quantity": "2", "unit": "tbsp", "item": "garam masala"}
            ],
            "instructions": [
                "Saute onion and tomatoes.",
                "Add spices and chickpeas.",
                "Simmer until thick and flavorful."
            ],
            "nutrition": {"calories": "380 kcal", "protein": "14 g", "carbs": "48 g", "fat": "12 g"},
            "substitutions": [
                {"original": "chickpeas", "substitute": "white beans", "note": "Texture remains hearty."},
                {"original": "garam masala", "substitute": "curry powder", "note": "Different but workable spice blend."},
                {"original": "onion", "substitute": "shallots", "note": "Sweeter aromatic base."}
            ],
            "shopping_list": [
                {"category": "Pantry", "items": ["chickpeas", "garam masala", "salt"]},
                {"category": "Produce", "items": ["tomatoes", "onion", "cilantro"]}
            ],
            "related_recipes": [
                {"title": "Jeera Rice", "reason": "Classic pairing."},
                {"title": "Aloo Gobi", "reason": "Vegetarian side dish match."},
                {"title": "Cucumber Raita", "reason": "Balances spice with cooling dairy."}
            ]
        }
    }
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        for item in DEMO_RECIPES:
            existing = db.query(RecipeRecord).filter_by(url=item["url"]).first()
            if existing:
                existing.title = item["title"]
                existing.cuisine = item["cuisine"]
                existing.difficulty = item["difficulty"]
                existing.raw_html = "<html><body>Demo content</body></html>"
                existing.raw_text = f"Demo source for {item['title']}"
                existing.recipe_payload = item["recipe_payload"]
                existing.extracted_at = datetime.now(timezone.utc)
            else:
                db.add(
                    RecipeRecord(
                        url=item["url"],
                        title=item["title"],
                        cuisine=item["cuisine"],
                        difficulty=item["difficulty"],
                        raw_html="<html><body>Demo content</body></html>",
                        raw_text=f"Demo source for {item['title']}",
                        recipe_payload=item["recipe_payload"],
                        extracted_at=datetime.now(timezone.utc),
                    )
                )
        db.commit()
        print("Seeded demo recipe data.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
