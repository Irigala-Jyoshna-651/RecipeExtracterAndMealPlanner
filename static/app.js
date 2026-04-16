const state = {
  selectedRecipeIds: new Set(),
};

const recipeUrlInput = document.getElementById("recipe-url");
const extractButton = document.getElementById("extract-button");
const extractStatus = document.getElementById("extract-status");
const recipeResults = document.getElementById("recipe-results");
const historyBody = document.getElementById("history-table-body");
const detailsModal = document.getElementById("details-modal");
const modalContent = document.getElementById("modal-content");
const mealPlannerCard = document.getElementById("meal-planner-card");
const mealPlanResults = document.getElementById("meal-plan-results");
const urlPreview = document.getElementById("url-preview");

document.querySelectorAll(".tab-button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tab-button").forEach((tab) => tab.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((panel) => panel.classList.remove("active"));
    button.classList.add("active");
    document.getElementById(`${button.dataset.tab}-tab`).classList.add("active");
  });
});

document.getElementById("close-modal-button").addEventListener("click", () => detailsModal.close());
document.getElementById("refresh-history-button").addEventListener("click", loadHistory);
document.getElementById("build-plan-button").addEventListener("click", buildMealPlan);
extractButton.addEventListener("click", extractRecipe);
recipeUrlInput.addEventListener("input", renderUrlPreview);
detailsModal.addEventListener("click", (event) => {
  if (event.target === detailsModal) detailsModal.close();
});

async function extractRecipe() {
  const url = recipeUrlInput.value.trim();
  if (!url) {
    extractStatus.textContent = "Please enter a recipe blog URL.";
    return;
  }

  setStatus("Extracting recipe...");
  try {
    const response = await fetch("/api/recipes/extract", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Extraction failed");
    renderRecipe(data, recipeResults);
    setStatus(data.cached ? "Recipe loaded from saved history." : "Recipe extracted successfully.");
    await loadHistory();
  } catch (error) {
    setStatus(error.message);
  }
}

async function loadHistory() {
  const response = await fetch("/api/recipes");
  const data = await response.json();
  historyBody.innerHTML = "";

  if (!data.items.length) {
    historyBody.innerHTML = `<tr><td colspan="6" class="empty-state">No saved recipes yet.</td></tr>`;
    updateMealPlannerVisibility();
    return;
  }

  data.items.forEach((item) => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td><input type="checkbox" ${state.selectedRecipeIds.has(item.id) ? "checked" : ""} data-id="${item.id}" /></td>
      <td>${item.title}</td>
      <td>${item.cuisine}</td>
      <td>${item.difficulty}</td>
      <td>${new Date(item.extracted_at).toLocaleString()}</td>
      <td><button class="secondary-button" data-details="${item.id}">Details</button></td>
    `;
    historyBody.appendChild(row);
  });

  historyBody.querySelectorAll("input[type='checkbox']").forEach((checkbox) => {
    checkbox.addEventListener("change", () => {
      const id = Number(checkbox.dataset.id);
      if (checkbox.checked) state.selectedRecipeIds.add(id);
      else state.selectedRecipeIds.delete(id);
      updateMealPlannerVisibility();
    });
  });

  historyBody.querySelectorAll("[data-details]").forEach((button) => {
    button.addEventListener("click", async () => {
      await openRecipeDetails(button.dataset.details);
    });
  });

  updateMealPlannerVisibility();
}

async function openRecipeDetails(recipeId) {
  const response = await fetch(`/api/recipes/${recipeId}`);
  const data = await response.json();
  renderRecipe(data, modalContent);
  detailsModal.showModal();
}

async function buildMealPlan() {
  const ids = Array.from(state.selectedRecipeIds);
  if (ids.length < 3 || ids.length > 5) {
    mealPlanResults.innerHTML = `<p class="status-text">Select 3 to 5 recipes in the history tab first.</p>`;
    return;
  }

  mealPlanResults.innerHTML = `<p class="status-text">Building combined shopping list...</p>`;
  const response = await fetch("/api/meal-plans", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ recipe_ids: ids }),
  });
  const data = await response.json();

  mealPlanResults.innerHTML = `
    <div class="recipe-grid">
      ${data.combined_shopping_list
        .map(
          (group) => `
            <div class="panel">
              <h3>${group.category}</h3>
              <ul>${group.items.map((item) => `<li>${item}</li>`).join("")}</ul>
            </div>
          `
        )
        .join("")}
    </div>
  `;
}

function updateMealPlannerVisibility() {
  mealPlannerCard.classList.toggle("hidden", state.selectedRecipeIds.size === 0);
}

function renderRecipe(data, target) {
  const recipe = data.recipe;
  target.innerHTML = `
    <section class="card summary-card">
      <h2>${recipe.title}</h2>
      <p class="muted">${data.url}</p>
      <p class="muted">${data.cached ? "Loaded from cache." : "Freshly extracted from source."}</p>
      <p class="muted">${data.source_preview || ""}</p>
      <div class="meta-strip">
        <span class="pill">${recipe.cuisine_type}</span>
        <span class="pill">${recipe.difficulty}</span>
        <span class="pill">Prep: ${recipe.prep_time}</span>
        <span class="pill">Cook: ${recipe.cook_time}</span>
        <span class="pill">Total: ${recipe.total_time}</span>
        <span class="pill">${recipe.servings}</span>
      </div>
    </section>
    <section class="recipe-grid">
      <article class="panel">
        <h3>Ingredients</h3>
        <ul>${recipe.ingredients.map((item) => `<li>${[item.quantity, item.unit, item.item].filter(Boolean).join(" ")}</li>`).join("")}</ul>
      </article>
      <article class="panel">
        <h3>Instructions</h3>
        <ol>${recipe.instructions.map((step) => `<li>${step}</li>`).join("")}</ol>
      </article>
      <article class="panel">
        <h3>Nutrition</h3>
        <ul>
          <li>Calories: ${recipe.nutrition.calories}</li>
          <li>Protein: ${recipe.nutrition.protein}</li>
          <li>Carbs: ${recipe.nutrition.carbs}</li>
          <li>Fat: ${recipe.nutrition.fat}</li>
        </ul>
      </article>
      <article class="panel">
        <h3>Substitutions</h3>
        <ul>${recipe.substitutions.map((sub) => `<li><strong>${sub.original}</strong> -> ${sub.substitute} ${sub.note ? `(${sub.note})` : ""}</li>`).join("")}</ul>
      </article>
      <article class="panel">
        <h3>Shopping List</h3>
        <ul>${recipe.shopping_list.map((group) => `<li><strong>${group.category}:</strong> ${group.items.join(", ")}</li>`).join("")}</ul>
      </article>
      <article class="panel">
        <h3>Related Recipes</h3>
        <ul>${recipe.related_recipes.map((item) => `<li><strong>${item.title}</strong>: ${item.reason}</li>`).join("")}</ul>
      </article>
    </section>
  `;
}

function setStatus(message) {
  extractStatus.textContent = message;
}

function activateTab(tabName) {
  document.querySelectorAll(".tab-button").forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.tab === tabName);
  });
  document.querySelectorAll(".tab-panel").forEach((panel) => {
    panel.classList.toggle("active", panel.id === `${tabName}-tab`);
  });
}

function renderUrlPreview() {
  const value = recipeUrlInput.value.trim();
  if (!value) {
    urlPreview.classList.add("hidden");
    urlPreview.textContent = "";
    return;
  }

  try {
    const parsed = new URL(value);
    urlPreview.textContent = `Preview: ${parsed.hostname}${parsed.pathname}`;
    urlPreview.classList.remove("hidden");
  } catch {
    urlPreview.textContent = "Enter a valid recipe blog URL.";
    urlPreview.classList.remove("hidden");
  }
}

async function bootstrap() {
  const params = new URLSearchParams(window.location.search);
  const tab = params.get("tab");
  if (tab === "history" || tab === "extract") {
    activateTab(tab);
  }

  await loadHistory();

  const detailsId = params.get("details");
  if (detailsId) {
    if (tab !== "history") activateTab("history");
    await openRecipeDetails(detailsId);
  }
}

bootstrap();
