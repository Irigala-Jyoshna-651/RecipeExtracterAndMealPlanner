import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.schemas import ExtractRequest, HistoryResponse, MealPlannerRequest, MealPlannerResponse, RecipeResponse
from app.services.recipe_service import RecipeService

app = FastAPI(title="Recipe Extractor & Meal Planner")
service = RecipeService()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

BASE_DIR = Path(__file__).resolve().parents[1]
static_dir = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
def root() -> FileResponse:
    return FileResponse(static_dir / "index.html")


@app.post("/api/recipes/extract", response_model=RecipeResponse)
def extract_recipe(payload: ExtractRequest, db: Session = Depends(get_db)) -> RecipeResponse:
    try:
        return service.extract_recipe(db, str(payload.url), payload.force_refresh)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/recipes", response_model=HistoryResponse)
def list_recipes(db: Session = Depends(get_db)) -> HistoryResponse:
    return HistoryResponse(items=service.list_history(db))


@app.get("/api/recipes/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)) -> RecipeResponse:
    recipe = service.get_recipe(db, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@app.post("/api/meal-plans", response_model=MealPlannerResponse)
def meal_plan(payload: MealPlannerRequest, db: Session = Depends(get_db)) -> MealPlannerResponse:
    return service.build_meal_plan(db, payload.recipe_ids)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)
