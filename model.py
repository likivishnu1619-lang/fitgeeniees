"""Lightweight recommendation model — no heavy deps required."""

# ─── BMI & TDEE Helpers ────────────────────────────────────────────────────────

def calculate_bmi(weight_kg, height_cm):
    h = height_cm / 100
    return round(weight_kg / (h ** 2), 1)

def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def calculate_tdee(weight, height, age, gender, activity):
    # Mifflin-St Jeor BMR
    if gender == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    activity_multipliers = {
        "sedentary":   1.2,
        "light":       1.375,
        "moderate":    1.55,
        "active":      1.725,
        "very_active": 1.9
    }
    return round(bmr * activity_multipliers.get(activity, 1.2))

# ─── Rule-Based ML-Style Classifier ──────────────────────────────────────────

WORKOUT_PLANS = {
    "weight_loss": {
        "name": "Fat Burn Program",
        "days_per_week": 5,
        "sessions": [
            {"day": "Monday",    "type": "Cardio",           "exercises": ["30 min brisk walk/jog", "20 min cycling", "10 min jump rope"]},
            {"day": "Tuesday",   "type": "Full Body Strength","exercises": ["3×12 squats", "3×10 push-ups", "3×12 lunges", "3×10 dumbbell rows"]},
            {"day": "Wednesday", "type": "HIIT",              "exercises": ["5 rounds: 40s burpees / 20s rest", "5 rounds: 40s mountain climbers / 20s rest", "5 rounds: 40s high knees / 20s rest"]},
            {"day": "Thursday",  "type": "Yoga / Stretch",   "exercises": ["15 min yoga flow", "10 min foam rolling", "5 min breathing"]},
            {"day": "Friday",    "type": "Cardio + Core",    "exercises": ["25 min jogging", "3×20 crunches", "3×30s plank", "3×15 leg raises"]},
        ],
        "tip": "Keep heart rate at 65–75% max for best fat burn. Stay consistent!"
    },
    "muscle_gain": {
        "name": "Muscle Builder Program",
        "days_per_week": 5,
        "sessions": [
            {"day": "Monday",    "type": "Chest & Triceps",  "exercises": ["4×10 bench press", "3×12 incline dumbbell press", "3×12 tricep dips", "3×15 cable pushdown"]},
            {"day": "Tuesday",   "type": "Back & Biceps",    "exercises": ["4×8 deadlifts", "4×10 pull-ups", "3×12 barbell rows", "3×15 hammer curls"]},
            {"day": "Wednesday", "type": "Rest / Light Cardio","exercises": ["20 min walk", "Stretching routine"]},
            {"day": "Thursday",  "type": "Legs",             "exercises": ["4×10 squats", "4×10 leg press", "3×12 Romanian deadlift", "3×15 calf raises"]},
            {"day": "Friday",    "type": "Shoulders & Core", "exercises": ["4×10 overhead press", "3×12 lateral raises", "3×12 front raises", "3×30s plank"]},
        ],
        "tip": "Progressive overload is key — increase weight every 1–2 weeks. Eat in a caloric surplus."
    },
    "maintenance": {
        "name": "Balanced Fitness Program",
        "days_per_week": 4,
        "sessions": [
            {"day": "Monday",    "type": "Full Body Strength","exercises": ["3×10 squats", "3×10 push-ups", "3×10 dumbbell rows", "3×10 shoulder press"]},
            {"day": "Wednesday", "type": "Cardio",            "exercises": ["30 min jog", "10 min cool-down walk"]},
            {"day": "Friday",    "type": "Full Body Strength","exercises": ["3×10 deadlifts", "3×10 bench press", "3×10 pull-ups", "3×12 lunges"]},
            {"day": "Saturday",  "type": "Active Recovery",   "exercises": ["30 min cycling or swim", "15 min stretching"]},
        ],
        "tip": "Consistency over intensity. Mix cardio and strength for overall health."
    }
}

DIET_PLANS = {
    "weight_loss": {
        "name": "Calorie Deficit Plan",
        "meals": {
            "breakfast": ["Oats with banana and almond milk", "2 boiled eggs + black coffee"],
            "morning_snack": ["1 apple or pear", "Handful of almonds (20g)"],
            "lunch": ["Grilled chicken breast 150g + quinoa + salad", "Lentil soup with whole-grain bread"],
            "evening_snack": ["Greek yogurt (low fat)", "Carrot sticks with hummus"],
            "dinner": ["Baked fish 150g + steamed vegetables", "Tofu stir-fry with brown rice (small portion)"],
        },
        "foods_to_eat": ["Lean proteins", "Leafy greens", "Berries", "Whole grains", "Legumes", "Green tea"],
        "foods_to_avoid": ["Sugary drinks", "Fried food", "White bread", "Alcohol", "Processed snacks"],
        "hydration": "Drink 3–4 litres of water daily"
    },
    "muscle_gain": {
        "name": "High-Protein Surplus Plan",
        "meals": {
            "breakfast": ["5 scrambled eggs + oats + banana", "Protein shake + whole-grain toast with peanut butter"],
            "morning_snack": ["Cottage cheese (200g) + fruit", "Mixed nuts + protein bar"],
            "lunch": ["250g chicken breast + white rice + broccoli", "Beef steak 200g + sweet potato + salad"],
            "evening_snack": ["Greek yogurt + granola", "Whole grain bread + tuna"],
            "dinner": ["Salmon 200g + pasta + vegetables", "Chicken curry with basmati rice"],
            "post_workout": ["Whey protein shake + banana", "Chocolate milk + boiled eggs"]
        },
        "foods_to_eat": ["Chicken", "Eggs", "Salmon", "Beef", "Milk", "Cheese", "Rice", "Sweet potato", "Legumes"],
        "foods_to_avoid": ["Excessive alcohol", "Deep-fried foods", "High-sugar junk food"],
        "hydration": "Drink 3–4 litres of water daily. Add electrolytes post-workout."
    },
    "maintenance": {
        "name": "Balanced Nutrition Plan",
        "meals": {
            "breakfast": ["Whole-grain cereal + milk + fruit", "Avocado toast + 2 eggs"],
            "morning_snack": ["Mixed nuts", "Seasonal fruit"],
            "lunch": ["Grilled chicken/fish + vegetables + brown rice", "Vegetable dal + roti + salad"],
            "evening_snack": ["Hummus + veggie sticks", "Yogurt with seeds"],
            "dinner": ["Light soup + grilled protein + veggies", "Stir-fry with tofu/chicken + noodles"]
        },
        "foods_to_eat": ["Variety of vegetables", "Lean proteins", "Whole grains", "Healthy fats", "Fruits"],
        "foods_to_avoid": ["Excessive junk food", "Too much sugar", "Processed meats"],
        "hydration": "Drink 2.5–3 litres of water daily"
    }
}

# ─── Simple Feature-Based Classifier (mimics ML) ─────────────────────────────

def classify_goal(goal, bmi, age, activity):
    """Refine stated goal using basic heuristics with BMI/age/activity.

    Parameters bmi, age, activity are used to avoid unused-parameter warnings
    and to provide small automatic overrides for safety.
    """
    goal = (goal or "").lower()

    # If BMI indicates obesity, prefer weight loss unless explicit muscle gain
    if bmi is not None and bmi >= 30:
        if goal in ["gain_muscle", "muscle_gain", "build_muscle"]:
            return "muscle_gain"
        return "weight_loss"

    # Elderly users should default to maintenance unless they request otherwise
    if age is not None and int(age) >= 65:
        if goal in ["gain_muscle", "muscle_gain"]:
            return "muscle_gain"
        return "maintenance"

    # Activity-based hint: very active users likely want maintenance or muscle
    act = (activity or "").lower()
    if act in ["very_active", "active"] and goal not in ["lose_weight", "weight_loss"]:
        return "maintenance" if goal == "" else ("muscle_gain" if "muscle" in goal else "maintenance")

    # Direct mapping
    if goal in ["lose_weight", "weight_loss"]:
        return "weight_loss"
    if goal in ["gain_muscle", "muscle_gain", "build_muscle"]:
        return "muscle_gain"
    return "maintenance"

def recommend(user_data):
    age      = int(user_data["age"])
    weight   = float(user_data["weight"])
    height   = float(user_data["height"])
    gender   = user_data["gender"].lower()
    activity = user_data["activity"].lower()
    goal     = user_data["goal"].lower()

    bmi      = calculate_bmi(weight, height)
    bmi_cat  = bmi_category(bmi)
    tdee     = calculate_tdee(weight, height, age, gender, activity)
    plan_key = classify_goal(goal, bmi, age, activity)

    # Calorie target based on goal
    if plan_key == "weight_loss":
        calorie_target = tdee - 400
        macro_protein  = round(weight * 2.0)      # g
        macro_carbs    = round(weight * 2.5)
        macro_fat      = round(weight * 0.8)
    elif plan_key == "muscle_gain":
        calorie_target = tdee + 350
        macro_protein  = round(weight * 2.2)
        macro_carbs    = round(weight * 4.0)
        macro_fat      = round(weight * 1.0)
    else:
        calorie_target = tdee
        macro_protein  = round(weight * 1.8)
        macro_carbs    = round(weight * 3.0)
        macro_fat      = round(weight * 0.9)

    workout = WORKOUT_PLANS[plan_key]
    diet    = DIET_PLANS[plan_key]

    return {
        "user": {
            "name":     user_data["name"],
            "age":      age,
            "weight":   weight,
            "height":   height,
            "gender":   gender.capitalize(),
            "activity": activity.replace("_", " ").capitalize(),
            "goal":     goal.replace("_", " ").capitalize()
        },
        "stats": {
            "bmi":            bmi,
            "bmi_category":   bmi_cat,
            "tdee":           tdee,
            "calorie_target": calorie_target
        },
        "macros": {
            "protein_g": macro_protein,
            "carbs_g":   macro_carbs,
            "fat_g":     macro_fat
        },
        "workout_plan": workout,
        "diet_plan":    diet,
        "plan_type":    plan_key
    }
