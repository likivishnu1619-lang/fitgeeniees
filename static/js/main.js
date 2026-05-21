// ─── Activity Picker ──────────────────────────────────────────────────────────
const activityInput = document.getElementById("activity");
document.querySelectorAll(".act-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".act-btn").forEach(b => b.classList.remove("selected"));
    btn.classList.add("selected");
    activityInput.value = btn.dataset.value;
    document.getElementById("err-activity").textContent = "";
  });
});

// ─── Goal Picker ─────────────────────────────────────────────────────────────
const goalInput = document.getElementById("goal");
document.querySelectorAll(".goal-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".goal-btn").forEach(b => b.classList.remove("selected"));
    btn.classList.add("selected");
    goalInput.value = btn.dataset.value;
    document.getElementById("err-goal").textContent = "";
  });
});

// ─── Validation ───────────────────────────────────────────────────────────────
function validateForm(data) {
  let valid = true;
  const errors = {};

  if (!data.name.trim()) {
    errors.name = "Please enter your name.";
    valid = false;
  }
  const age = parseInt(data.age);
  if (!data.age || isNaN(age) || age < 10 || age > 100) {
    errors.age = "Enter a valid age (10–100).";
    valid = false;
  }
  const weight = parseFloat(data.weight);
  if (!data.weight || isNaN(weight) || weight < 20 || weight > 300) {
    errors.weight = "Enter a valid weight (20–300 kg).";
    valid = false;
  }
  const height = parseFloat(data.height);
  if (!data.height || isNaN(height) || height < 100 || height > 250) {
    errors.height = "Enter a valid height (100–250 cm).";
    valid = false;
  }
  if (!data.gender) {
    errors.gender = "Please select your gender.";
    valid = false;
  }
  if (!data.activity) {
    errors.activity = "Please choose an activity level.";
    valid = false;
  }
  if (!data.goal) {
    errors.goal = "Please select your goal.";
    valid = false;
  }

  // Show errors
  ["name","age","weight","height","gender","activity","goal"].forEach(f => {
    const el = document.getElementById(`err-${f}`);
    if (el) el.textContent = errors[f] || "";
  });

  return valid;
}

// ─── Form Submission ──────────────────────────────────────────────────────────
const form       = document.getElementById("fitnessForm");
const submitBtn  = document.getElementById("submitBtn");
const btnText    = submitBtn.querySelector(".btn-text");
const btnSpinner = submitBtn.querySelector(".btn-spinner");
const formError  = document.getElementById("formError");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  const data = {
    name:     document.getElementById("name").value.trim(),
    age:      document.getElementById("age").value,
    weight:   document.getElementById("weight").value,
    height:   document.getElementById("height").value,
    gender:   document.getElementById("gender").value,
    activity: activityInput.value,
    goal:     goalInput.value,
  };

  if (!validateForm(data)) return;

  // Show loading state
  btnText.style.display    = "none";
  btnSpinner.style.display = "inline";
  submitBtn.disabled       = true;
  formError.style.display  = "none";

  try {
    const response = await fetch("/api/recommend", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || "Server error. Please try again.");
    }

    // Store result in sessionStorage and navigate to result page
    sessionStorage.setItem("fitResult", JSON.stringify(result));
    window.location.href = "/result";

  } catch (err) {
    formError.textContent   = "❌ " + err.message;
    formError.style.display = "block";
    btnText.style.display   = "inline";
    btnSpinner.style.display = "none";
    submitBtn.disabled       = false;
  }
});
