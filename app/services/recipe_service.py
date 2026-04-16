from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models import RecipeRecord
from app.schemas import HistoryItem, MealPlannerResponse, RecipeDetails, RecipeResponse, ShoppingCategory
from app.services.llm import RecipeLLMService
from app.services.scraper import RecipeScraper


class RecipeService:
    def __init__(self) -> None:
        self.scraper = RecipeScraper()
        self.llm = RecipeLLMService()

    def extract_recipe(self, db: Session, url: str, force_refresh: bool = False) -> RecipeResponse:
        existing = db.scalar(select(RecipeRecord).where(RecipeRecord.url == url))
        if existing and not force_refresh:
            return self._to_response(existing, cached=True)

        scraped = self.scraper.fetch(url)
        recipe = self.llm.build_recipe(
            url=url,
            page_title=scraped.title,
            meta_description=scraped.meta_description,
            page_text=scraped.text,
            recipe_schema=scraped.recipe_schema,
        )

        record = existing or RecipeRecord(url=url, title=recipe.title, cuisine=recipe.cuisine_type, difficulty=recipe.difficulty)
        record.title = recipe.title
        record.cuisine = recipe.cuisine_type
        record.difficulty = recipe.difficulty
        record.raw_html = scraped.html
        record.raw_text = scraped.text
        record.recipe_payload = recipe.model_dump()
        record.extracted_at = datetime.now(timezone.utc)

        if existing is None:
            db.add(record)
        db.commit()
        db.refresh(record)
        return self._to_response(record, cached=False)

    def list_history(self, db: Session) -> list[HistoryItem]:
        records = db.scalars(select(RecipeRecord).order_by(desc(RecipeRecord.extracted_at))).all()
        return [
            HistoryItem(
                id=record.id,
                title=record.title,
                cuisine=record.cuisine,
                difficulty=record.difficulty,
                extracted_at=record.extracted_at,
                url=record.url,
            )
            for record in records
        ]

    def get_recipe(self, db: Session, recipe_id: int) -> RecipeResponse | None:
        record = db.get(RecipeRecord, recipe_id)
        if record is None:
            return None
        return self._to_response(record, cached=False)

    def build_meal_plan(self, db: Session, recipe_ids: list[int]) -> MealPlannerResponse:
        records = db.scalars(select(RecipeRecord).where(RecipeRecord.id.in_(recipe_ids))).all()
        grouped: dict[str, set[str]] = defaultdict(set)

        for record in records:
            recipe = RecipeDetails.model_validate(record.recipe_payload)
            for category in recipe.shopping_list:
                for item in category.items:
                    grouped[category.category].add(item)

        combined = [
            ShoppingCategory(category=category, items=sorted(items))
            for category, items in sorted(grouped.items())
        ]

        return MealPlannerResponse(selected_recipe_ids=recipe_ids, combined_shopping_list=combined)

    def _to_response(self, record: RecipeRecord, cached: bool) -> RecipeResponse:
        preview = (record.raw_text or "").replace("\n", " ").strip()[:220]
        return RecipeResponse(
            id=record.id,
            url=record.url,
            recipe=RecipeDetails.model_validate(record.recipe_payload),
            extracted_at=record.extracted_at,
            cached=cached,
            source_preview=preview,
        )
