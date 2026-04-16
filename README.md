# Recipe Extractor & Meal Planner

This project is a complete DeepKlarity Technologies assignment submission built with a Python backend and a clean frontend UI. It accepts a recipe blog URL, scrapes the page content with BeautifulSoup, uses LangChain with Gemini to generate structured recipe insights, stores the output in a database, and presents the result in a two-tab interface with extraction history.

## Assignment Coverage

- Python backend only: FastAPI
- Scraping with BeautifulSoup
- LLM integration with Gemini via LangChain
- Database persistence with PostgreSQL-ready SQLAlchemy models
- Two frontend tabs:
  - Extract Recipe
  - Saved Recipes
- Details modal for saved recipes
- Prompt templates included
- Sample data included
- Screenshots included
- Optional meal planner bonus included

## Tech Stack

- Backend: FastAPI
- Frontend: HTML, CSS, vanilla JavaScript
- Database: PostgreSQL via SQLAlchemy
- LLM: Gemini via LangChain
- Scraping: BeautifulSoup and requests

## Features

- Accepts recipe blog URLs and extracts recipe content
- Parses and returns structured recipe data
- Generates:
  - nutrition estimate
  - ingredient substitutions
  - grouped shopping list
  - related recipes
- Stores extracted recipes with timestamps
- Reuses saved URLs through simple caching
- Displays extraction history in a table
- Opens full recipe details in a modal
- Supports optional meal planner mode for combining shopping lists
- Stores raw HTML and cleaned page text for auditability

## UI Overview

### Tab 1: Extract Recipe

- Recipe URL input
- Extract Recipe button
- URL preview
- Recipe summary card
- Ingredients
- Instructions
- Nutrition panel
- Substitutions
- Shopping list
- Related recipes

### Tab 2: Saved Recipes

- Table view with:
  - title
  - cuisine
  - difficulty
  - extraction date
- Details modal reusing the same recipe layout

## Project Structure

```text
app/
  main.py
  config.py
  database.py
  models.py
  schemas.py
  prompts.py
  services/
static/
prompts/
sample_data/
screenshots/
scripts/
docs/
```

## API Endpoints

### `POST /api/recipes/extract`

Extract a recipe from a blog URL.

Request:

```json
{
  "url": "https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/",
  "force_refresh": false
}
```

Response includes:

- recipe details
- ingredients
- instructions
- nutrition
- substitutions
- shopping list
- related recipes

### `GET /api/recipes`

Returns saved recipe history.

### `GET /api/recipes/{id}`

Returns full details for one saved recipe.

### `POST /api/meal-plans`

Builds a combined shopping list for 3 to 5 saved recipes.

## Setup Instructions

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate it

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create `.env`

Copy `.env.example` to `.env` and configure:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/recipe_planner
GEMINI_API_KEY=your_gemini_api_key
```

### 5. Start PostgreSQL

Create the database:

```sql
CREATE DATABASE recipe_planner;
```

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

or on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File run_app.ps1
```

### 7. Open in browser

```text
http://127.0.0.1:8000
```

## Screenshots

The required screenshots are available in `screenshots/`:

- `extract-page.png`
- `history-page.png`
- `details-modal.png`

## Sample Data

The `sample_data/` folder includes:

- tested recipe URLs
- sample JSON outputs

Current sample files:

- `tested_urls.txt`
- `grilled_cheese_sample.json`
- `spaghetti_carbonara_sample.json`

## Prompt Templates

The `prompts/` folder contains:

- `recipe_extraction.txt`
- `nutrition_estimation.txt`
- `substitution_generation.txt`
- `meal_planning.txt`

## Error Handling

The application handles:

- invalid or unreachable URLs
- missing recipe history records
- unavailable Gemini setup through a local fallback path
- repeated URLs through cached retrieval

## Submission Notes

- Backend is fully Python-based as required
- No external recipe APIs are used
- Scraping is done from recipe blog URLs only
- The project is PostgreSQL-ready for final evaluation
- A requirement audit is included in `docs/assignment_checklist.md`

## Important Notes

- For best assignment evaluation, run with:
  - PostgreSQL configured in `.env`
  - a valid Gemini API key
- If Gemini is not configured, the app still works with a deterministic fallback so the UI and storage flow can be demonstrated locally

## Repository

- GitHub Repository: `https://github.com/Irigala-Jyoshna-651/RecipeExtracterAndMealPlanner.git`

