from dataclasses import dataclass
import json

import requests
from bs4 import BeautifulSoup

from app.config import settings


@dataclass
class ScrapedContent:
    html: str
    text: str
    title: str
    meta_description: str
    recipe_schema: dict | None


class RecipeScraper:
    def fetch(self, url: str) -> ScrapedContent:
        response = requests.get(
            url,
            timeout=settings.request_timeout_seconds,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
                )
            },
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else "Untitled Recipe"
        meta = soup.find("meta", attrs={"name": "description"}) or soup.find(
            "meta", attrs={"property": "og:description"}
        )
        meta_description = meta.get("content", "").strip() if meta else ""

        recipe_schema = self._extract_recipe_schema(soup)

        for element in soup(["script", "style", "noscript"]):
            element.decompose()

        text = soup.get_text("\n", strip=True)
        condensed_text = "\n".join(line for line in text.splitlines() if line.strip())[:20000]

        return ScrapedContent(
            html=response.text,
            text=condensed_text,
            title=title,
            meta_description=meta_description,
            recipe_schema=recipe_schema,
        )

    def _extract_recipe_schema(self, soup: BeautifulSoup) -> dict | None:
        for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
            raw_content = script.string or script.get_text(strip=True)
            if not raw_content:
                continue
            try:
                payload = json.loads(raw_content)
            except json.JSONDecodeError:
                continue

            recipe = self._find_recipe_node(payload)
            if recipe:
                return recipe
        return None

    def _find_recipe_node(self, payload) -> dict | None:
        if isinstance(payload, list):
            for item in payload:
                recipe = self._find_recipe_node(item)
                if recipe:
                    return recipe
            return None

        if not isinstance(payload, dict):
            return None

        payload_type = payload.get("@type")
        if payload_type == "Recipe" or (isinstance(payload_type, list) and "Recipe" in payload_type):
            return payload

        if "@graph" in payload:
            return self._find_recipe_node(payload["@graph"])

        return None
