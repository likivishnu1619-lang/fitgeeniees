// ─── Load Data from sessionStorage ───────────────────────────────────────────
const raw = sessionStorage.getItem("fitResult");

if (!raw) {
  window.location.href = "/";
}

const d = JSON.parse(raw);

const PLAN_LABELS = {
  weight_loss: "🔥 Fat Loss Programme",
  muscle_gain: "💪 Muscle Building Programme",
  maintenance: "⚖️ Balanced Fitness Programme"
};

// ─── Hero ─────────────────────────────────────────────────────────────────────
document.getElementById("heroName").textContent     = d.user.name;
document.getElementById("heroPlanType").textContent = PLAN_LABELS[d.plan_type] || d.plan_type;
document.getElementById("statBMI").textContent      = d.stats.bmi;
document.getElementById("statBMICat").textContent   = d.stats.bmi_category;
document.getElementById("statTDEE").textContent     = d.stats.tdee.toLocaleString();
document.getElementById("statTarget").textContent   = d.stats.calorie_target.toLocaleString();

// ─── Macros ───────────────────────────────────────────────────────────────────
document.getElementById("macroProtein").textContent = d.macros.protein_g;
document.getElementById("macroCarbs").textContent   = d.macros.carbs_g;
document.getElementById("macroFat").textContent     = d.macros.fat_g;

// ─── Workout ──────────────────────────────────────────────────────────────────
document.getElementById("workoutName").textContent = d.workout_plan.name;
document.getElementById("workoutTip").textContent  = "💡 " + d.workout_plan.tip;

const workoutContainer = document.getElementById("workoutDays");
d.workout_plan.sessions.forEach(session => {
  const card = document.createElement("div");
  card.className = "workout-day-card";
  card.innerHTML = `
    <div class="wd-day">${session.day}</div>
    <div class="wd-type">${session.type}</div>
    <ul class="wd-exercises">
      ${session.exercises.map(ex => `<li>${ex}</li>`).join("")}
    </ul>
  `;
  workoutContainer.appendChild(card);
});

// ─── Diet ─────────────────────────────────────────────────────────────────────
document.getElementById("dietName").textContent = d.diet_plan.name;

const mealsGrid = document.getElementById("mealsGrid");
const mealLabels = {
  breakfast:     "🌅 Breakfast",
  morning_snack: "🍎 Morning Snack",
  lunch:         "🍱 Lunch",
  evening_snack: "🥜 Evening Snack",
  dinner:        "🌙 Dinner",
  post_workout:  "⚡ Post-Workout"
};

Object.entries(d.diet_plan.meals).forEach(([key, options]) => {
  const card = document.createElement("div");
  card.className = "meal-card";
  card.innerHTML = `
    <div class="meal-name">${mealLabels[key] || key}</div>
    <ul class="meal-options">
      ${options.map(opt => `<li>${opt}</li>`).join("")}
    </ul>
  `;
  mealsGrid.appendChild(card);
});

// Foods to eat
const foodsEatEl = document.getElementById("foodsEat");
d.diet_plan.foods_to_eat.forEach(f => {
  const li = document.createElement("li");
  li.textContent = f;
  foodsEatEl.appendChild(li);
});

// Foods to avoid
const foodsAvoidEl = document.getElementById("foodsAvoid");
d.diet_plan.foods_to_avoid.forEach(f => {
  const li = document.createElement("li");
  li.textContent = f;
  foodsAvoidEl.appendChild(li);
});

// Hydration
document.getElementById("hydration").textContent = d.diet_plan.hydration;

// ─── Show result (hide loading) ───────────────────────────────────────────────
document.getElementById("loadingOverlay").style.display = "none";
document.getElementById("resultMain").style.display     = "flex";
