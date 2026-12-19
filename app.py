
import streamlit as st
import requests
import json
import base64
import uuid
import pandas as pd

from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo


# ==========================================================
# NOURISH — PERSONAL FOOD & NUTRITION COMPANION
# Streamlit + GitHub JSON storage
# ==========================================================

st.set_page_config(
    page_title="Nourish | Your Nutrition Companion",
    page_icon="🥑",
    layout="wide",
    initial_sidebar_state="collapsed"
)

TZ = ZoneInfo("Asia/Kolkata")
API = "https://api.github.com"


# ==========================================================
# DESIGN
# ==========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f5faf6;
}

.block-container {
    max-width: 1150px;
    padding: 1rem 1rem 3rem;
}

.hero {
    background: linear-gradient(120deg,#123c2b,#27845b);
    padding: 27px;
    border-radius: 22px;
    color: white;
    margin-bottom: 22px;
}

.hero h1 {
    color: white;
    font-size: 34px;
    font-weight: 800;
}

.hero p {
    color: #d7f0df;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e4eee7;
    border-radius: 16px;
    padding: 15px;
}

.stButton button {
    border-radius: 12px;
    min-height: 43px;
    font-weight: 700;
}

.stButton button[kind="primary"] {
    background: #207650;
    border-color: #207650;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #e4eee7;
    border-radius: 16px;
    padding: 16px;
}

div[data-testid="stTabs"] button {
    font-weight: 700;
}

.card {
    background: white;
    padding: 17px;
    border-radius: 16px;
    border: 1px solid #e4eee7;
    margin-bottom: 10px;
}

.small-muted {
    color: #6b8174;
    font-size: 13px;
}

@media(max-width:640px) {
    .block-container {
        padding: .6rem .6rem 3rem;
    }
    .hero {
        padding: 19px;
    }
    .hero h1 {
        font-size: 27px;
    }
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🥑 Nourish</h1>
    <p>Your personal food, nutrition and wellness companion.</p>
    <b>Understand your body. Improve your food habits.</b>
</div>
""", unsafe_allow_html=True)


# ==========================================================
# INDIAN FOOD DATABASE
# Values are approximate per 100 g edible portion.
# Recipes and preparation methods can change actual values.
# ==========================================================

FOOD_DB = {
    "Idli":       {"calories": 145, "protein": 4.5, "carbs": 30, "fat": 0.7, "fiber": 1.5, "category": "Breakfast"},
    "Plain dosa": {"calories": 168, "protein": 4, "carbs": 29, "fat": 3.5, "fiber": 1.5, "category": "Breakfast"},
    "Masala dosa":{"calories": 220, "protein": 4, "carbs": 32, "fat": 8, "fiber": 2, "category": "Breakfast"},
    "Upma":       {"calories": 150, "protein": 4, "carbs": 25, "fat": 4, "fiber": 2, "category": "Breakfast"},
    "Poha":       {"calories": 130, "protein": 2.5, "carbs": 26, "fat": 2.5, "fiber": 1.5, "category": "Breakfast"},
    "Pesarattu":  {"calories": 160, "protein": 8, "carbs": 24, "fat": 3, "fiber": 4, "category": "Breakfast"},
    "Pongal":     {"calories": 160, "protein": 4, "carbs": 26, "fat": 4, "fiber": 1.5, "category": "Breakfast"},
    "Chapati":    {"calories": 297, "protein": 9, "carbs": 52, "fat": 4, "fiber": 7, "category": "Grains"},
    "Cooked rice":{"calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3, "fiber": 0.4, "category": "Grains"},
    "Brown rice cooked":{"calories": 123, "protein": 2.7, "carbs": 26, "fat": 1, "fiber": 1.8, "category": "Grains"},
    "Dal cooked":{"calories": 116, "protein": 9, "carbs": 20, "fat": 0.4, "fiber": 7.9, "category": "Protein"},
    "Chana cooked":{"calories": 164, "protein": 8.9, "carbs": 27, "fat": 2.6, "fiber": 7.6, "category": "Protein"},
    "Rajma cooked":{"calories": 127, "protein": 8.7, "carbs": 22.8, "fat": 0.5, "fiber": 6.4, "category": "Protein"},
    "Paneer":     {"calories": 265, "protein": 18.3, "carbs": 1.2, "fat": 20.8, "fiber": 0, "category": "Protein"},
    "Tofu":       {"calories": 76, "protein": 8, "carbs": 1.9, "fat": 4.8, "fiber": 0.3, "category": "Protein"},
    "Curd":       {"calories": 61, "protein": 3.5, "carbs": 4.7, "fat": 3.3, "fiber": 0, "category": "Dairy"},
    "Milk":       {"calories": 61, "protein": 3.2, "carbs": 4.8, "fat": 3.3, "fiber": 0, "category": "Dairy"},
    "Boiled egg": {"calories": 155, "protein": 13, "carbs": 1.1, "fat": 11, "fiber": 0, "category": "Protein"},
    "Banana":     {"calories": 89, "protein": 1.1, "carbs": 22.8, "fat": 0.3, "fiber": 2.6, "category": "Fruit"},
    "Apple":      {"calories": 52, "protein": 0.3, "carbs": 14, "fat": 0.2, "fiber": 2.4, "category": "Fruit"},
    "Orange":     {"calories": 47, "protein": 0.9, "carbs": 11.8, "fat": 0.1, "fiber": 2.4, "category": "Fruit"},
    "Papaya":     {"calories": 43, "protein": 0.5, "carbs": 11, "fat": 0.3, "fiber": 1.7, "category": "Fruit"},
    "Guava":      {"calories": 68, "protein": 2.6, "carbs": 14.3, "fat": 1, "fiber": 5.4, "category": "Fruit"},
    "Almonds":    {"calories": 579, "protein": 21.2, "carbs": 21.6, "fat": 49.9, "fiber": 12.5, "category": "Nuts"},
    "Peanuts":    {"calories": 567, "protein": 25.8, "carbs": 16.1, "fat": 49.2, "fiber": 8.5, "category": "Nuts"},
    "Oats dry":   {"calories": 389, "protein": 16.9, "carbs": 66.3, "fat": 6.9, "fiber": 10.6, "category": "Grains"},
    "Broccoli":   {"calories": 34, "protein": 2.8, "carbs": 6.6, "fat": 0.4, "fiber": 2.6, "category": "Vegetable"},
    "Carrot":     {"calories": 41, "protein": 0.9, "carbs": 9.6, "fat": 0.2, "fiber": 2.8, "category": "Vegetable"},
    "Spinach":    {"calories": 23, "protein": 2.9, "carbs": 3.6, "fat": 0.4, "fiber": 2.2, "category": "Vegetable"},
    "Potato boiled":{"calories": 87, "protein": 1.9, "carbs": 20.1, "fat": 0.1, "fiber": 1.8, "category": "Vegetable"},
    "Chicken cooked":{"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6, "fiber": 0, "category": "Protein"},
    "Fish cooked":{"calories": 128, "protein": 26, "carbs": 0, "fat": 2.7, "fiber": 0, "category": "Protein"},
    "Sambar":     {"calories": 65, "protein": 3, "carbs": 10, "fat": 1.5, "fiber": 2, "category": "Meal"},
    "Vegetable curry":{"calories": 90, "protein": 2.5, "carbs": 10, "fat": 4.5, "fiber": 3, "category": "Meal"},
    "Rasam":      {"calories": 35, "protein": 1.5, "carbs": 5, "fat": 1, "fiber": 0.8, "category": "Meal"},
    "Biryani veg":{"calories": 170, "protein": 4, "carbs": 25, "fat": 6, "fiber": 1.5, "category": "Meal"},
    "Biryani chicken":{"calories": 190, "protein": 9, "carbs": 24, "fat": 7, "fiber": 1, "category": "Meal"},
}


# ==========================================================
# GITHUB CONFIGURATION
# ==========================================================

def github_config():
    cfg = st.secrets["github"]
    return {
        "token": cfg["token"],
        "owner": cfg["owner"],
        "repo": cfg["repo"],
        "branch": cfg.get("branch", "main"),
        "path": cfg.get("data_path", "data/food_tracker.json")
    }


def github_headers(cfg):
    return {
        "Authorization": f"Bearer {cfg['token']}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }


def github_url(cfg):
    return (
        f"{API}/repos/{cfg['owner']}/"
        f"{cfg['repo']}/contents/{cfg['path']}"
    )


# ==========================================================
# DATA STRUCTURE
# ==========================================================

def default_data():
    return {
        "schema_version": 1,
        "updated_at": None,
        "profile": {
            "height_cm": 0,
            "weight_kg": 0,
            "age": 0,
            "sex": "",
            "activity": "Lightly active",
            "goal": "Maintain weight",
            "diet": "Vegetarian"
        },
        "foods": [],
        "water": {},
        "settings": {
            "favorites": []
        }
    }


def normalize_data(data):
    defaults = default_data()

    if not isinstance(data, dict):
        data = defaults

    for key, value in defaults.items():
        if key not in data:
            data[key] = value

    if not isinstance(data.get("profile"), dict):
        data["profile"] = defaults["profile"]

    for key, value in defaults["profile"].items():
        data["profile"].setdefault(key, value)

    if not isinstance(data.get("foods"), list):
        data["foods"] = []

    if not isinstance(data.get("water"), dict):
        data["water"] = {}

    if not isinstance(data.get("settings"), dict):
        data["settings"] = {}

    data["settings"].setdefault("favorites", [])

    return data


# ==========================================================
# LOAD AND SAVE GITHUB JSON
# ==========================================================

def load_data():
    cfg = github_config()

    response = requests.get(
        github_url(cfg),
        headers=github_headers(cfg),
        params={"ref": cfg["branch"]},
        timeout=25
    )

    if response.status_code == 404:
        return default_data(), None

    response.raise_for_status()
    result = response.json()

    content = base64.b64decode(
        result["content"]
    ).decode("utf-8")

    return normalize_data(json.loads(content)), result["sha"]


def save_data(data):
    cfg = github_config()

    data = normalize_data(data)
    data["updated_at"] = datetime.now(TZ).isoformat()

    # Always obtain the latest SHA before writing.
    # This reduces avoidable GitHub conflict errors.
    latest_response = requests.get(
        github_url(cfg),
        headers=github_headers(cfg),
        params={"ref": cfg["branch"]},
        timeout=25
    )

    sha = None

    if latest_response.status_code == 200:
        sha = latest_response.json().get("sha")
    elif latest_response.status_code != 404:
        latest_response.raise_for_status()

    payload = {
        "message": "Update Nourish food tracker",
        "content": base64.b64encode(
            json.dumps(
                data,
                indent=2,
                ensure_ascii=False
            ).encode("utf-8")
        ).decode("ascii"),
        "branch": cfg["branch"]
    }

    if sha:
        payload["sha"] = sha

    response = requests.put(
        github_url(cfg),
        headers={
            **github_headers(cfg),
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=30
    )

    if response.status_code in (409, 422):
        st.error(
            "GitHub rejected this save because the file changed "
            "at the same time. Reload the latest data and try again. "
            "Your unsaved changes have not been confirmed."
        )
        return False

    response.raise_for_status()

    result = response.json()
    st.session_state["github_sha"] = (
        result.get("content", {}).get("sha")
    )
    st.session_state["food_data"] = data

    return True


# ==========================================================
# LOAD APP DATA
# ==========================================================

if "food_data" not in st.session_state:
    try:
        data, sha = load_data()
        st.session_state["food_data"] = data
        st.session_state["github_sha"] = sha
    except Exception as e:
        st.error(f"Could not connect to GitHub storage: {e}")
        st.info(
            "Check your Streamlit Secrets, repository name, "
            "branch and GitHub token permissions."
        )
        st.stop()

data = normalize_data(st.session_state["food_data"])
today = datetime.now(TZ).date()


# ==========================================================
# NUTRITION CALCULATIONS
# ==========================================================

ACTIVITY_FACTORS = {
    "Sedentary": 1.20,
    "Lightly active": 1.375,
    "Moderately active": 1.55,
    "Very active": 1.725,
    "Extra active": 1.90
}


def calculate_nutrition(profile):
    try:
        height = float(profile.get("height_cm", 0))
        weight = float(profile.get("weight_kg", 0))
        age = int(profile.get("age", 0))
    except (TypeError, ValueError):
        return None

    if height <= 0 or weight <= 0 or age < 18:
        return None

    sex = profile.get("sex", "")
    activity = profile.get("activity", "Lightly active")
    goal = profile.get("goal", "Maintain weight")

    if sex not in ("Male", "Female"):
        return None

    height_m = height / 100
    bmi = weight / (height_m ** 2)

    if bmi < 18.5:
        bmi_category = "Below adult reference range"
    elif bmi < 25:
        bmi_category = "Within adult reference range"
    elif bmi < 30:
        bmi_category = "Above adult reference range"
    else:
        bmi_category = "High BMI range"

    if sex == "Male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    tdee = bmr * ACTIVITY_FACTORS.get(activity, 1.375)

    if goal == "Lose weight":
        calories = tdee - 300
    elif goal == "Gain weight":
        calories = tdee + 250
    else:
        calories = tdee

    calories = max(1200, calories)

    protein = weight * 1.2
    fat = calories * 0.30 / 9
    carbs = max(0, (calories - protein * 4 - fat * 9) / 4)
    fiber = calories * 14 / 1000
    water = weight * 33

    return {
        "bmi": round(bmi, 1),
        "bmi_category": bmi_category,
        "bmr": round(bmr),
        "tdee": round(tdee),
        "calories": round(calories),
        "protein": round(protein),
        "fat": round(fat),
        "carbs": round(carbs),
        "fiber": round(fiber),
        "water": round(water)
    }


def fallback_targets():
    return {
        "calories": 2000,
        "protein": 60,
        "carbs": 250,
        "fat": 67,
        "fiber": 28,
        "water": 2000,
        "bmi": 0,
        "bmr": 0,
        "tdee": 0,
        "bmi_category": "Profile incomplete"
    }


def daily_totals(records):
    fields = ["calories", "protein", "carbs", "fat", "fiber"]
    totals = {}

    for field in fields:
        totals[field] = sum(
            float(item.get(field, 0) or 0)
            for item in records
        )

    return totals


# ==========================================================
# FOOD SUGGESTIONS
# ==========================================================

def generate_suggestions(total, target, diet):
    suggestions = []

    if total["protein"] < target["protein"] * 0.8:
        if diet == "Vegan":
            options = "dal, chickpeas, rajma, tofu and soy foods"
        elif diet == "Vegetarian":
            options = "dal, chickpeas, paneer, curd and tofu"
        elif diet == "Eggetarian":
            options = "dal, chickpeas, paneer, curd, tofu and eggs"
        else:
            options = "dal, eggs, dairy, fish, chicken and legumes"

        suggestions.append(
            f"💪 Protein opportunity: consider {options} "
            "in a suitable portion."
        )

    if total["fiber"] < target["fiber"] * 0.8:
        suggestions.append(
            "🌿 Fibre opportunity: include vegetables, guava, "
            "beans, lentils, oats or whole grains."
        )

    if total["calories"] < target["calories"] * 0.5:
        suggestions.append(
            "🍽️ Your food log is still below half of the estimated "
            "daily energy target. If you have not logged all meals, "
            "add them to improve the accuracy of your report."
        )

    if total["fat"] > target["fat"] * 1.2:
        suggestions.append(
            "🥑 Review portions of oils, fried foods and high-fat "
            "ingredients. Include appropriate unsaturated fat sources."
        )

    if total["carbs"] > target["carbs"] * 1.2:
        suggestions.append(
            "🌾 Review carbohydrate portions and consider combining "
            "grains with protein-rich foods and vegetables."
        )

    if not suggestions:
        suggestions.append(
            "🌱 Keep building a varied eating pattern. Your food log "
            "is moving towards the current estimated targets."
        )

    return suggestions


def food_rating(calories, protein, fiber):
    # A simple logging guide, not a medical or scientific food grade.
    if protein >= 8 or fiber >= 5:
        return "Healthy"
    if calories > 350:
        return "Occasional"
    return "Moderate"


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.title("🥑 Nourish")
st.sidebar.caption("Your everyday wellness companion")

if st.sidebar.button("🔄 Reload latest GitHub data", use_container_width=True):
    try:
        latest, latest_sha = load_data()
        st.session_state["food_data"] = latest
        st.session_state["github_sha"] = latest_sha
        st.rerun()
    except Exception as e:
        st.sidebar.error(f"Reload failed: {e}")


# ==========================================================
# TABS
# ==========================================================

tabs = st.tabs([
    "🏠 Dashboard",
    "👤 My Profile",
    "＋ Add Food",
    "📖 Food Diary",
    "📊 Insights",
    "⚙️ Settings"
])


# ==========================================================
# PROFILE
# ==========================================================

with tabs[1]:
    st.subheader("👤 Your body profile")
    st.write(
        "Your profile helps estimate nutrition targets. "
        "These estimates are general starting points, not medical advice."
    )

    p = data["profile"]

    with st.form("profile_form"):
        c1, c2 = st.columns(2)

        with c1:
            height = st.number_input(
                "Height (cm)",
                min_value=100.0,
                max_value=250.0,
                value=float(p.get("height_cm", 170) or 170)
            )

            weight = st.number_input(
                "Current weight (kg)",
                min_value=25.0,
                max_value=300.0,
                value=float(p.get("weight_kg", 65) or 65)
            )

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=int(p.get("age", 25) or 25)
            )

            sex_options = ["Male", "Female", "Prefer not to specify"]
            old_sex = p.get("sex", "Prefer not to specify")
            sex_index = sex_options.index(old_sex) if old_sex in sex_options else 2

            sex = st.selectbox(
                "Sex used for metabolic equation",
                sex_options,
                index=sex_index
            )

        with c2:
            activity_options = list(ACTIVITY_FACTORS.keys())
            old_activity = p.get("activity", "Lightly active")
            activity = st.selectbox(
                "Activity level",
                activity_options,
                index=activity_options.index(old_activity)
                if old_activity in activity_options else 1
            )

            goal_options = ["Maintain weight", "Lose weight", "Gain weight"]
            old_goal = p.get("goal", "Maintain weight")
            goal = st.selectbox(
                "Your goal",
                goal_options,
                index=goal_options.index(old_goal)
                if old_goal in goal_options else 0
            )

            diet_options = ["Vegetarian", "Eggetarian", "Vegan", "Non-vegetarian"]
            old_diet = p.get("diet", "Vegetarian")
            diet = st.selectbox(
                "Diet preference",
                diet_options,
                index=diet_options.index(old_diet)
                if old_diet in diet_options else 0
            )

        submitted = st.form_submit_button(
            "Save my profile",
            type="primary",
            use_container_width=True
        )

        if submitted:
            data["profile"] = {
                "height_cm": height,
                "weight_kg": weight,
                "age": age,
                "sex": sex,
                "activity": activity,
                "goal": goal,
                "diet": diet
            }

            try:
                if save_data(data):
                    st.success("Profile saved successfully.")
                    st.rerun()
            except Exception as e:
                st.error(f"Could not save profile: {e}")

    nutrition = calculate_nutrition(data["profile"])

    if nutrition:
        st.divider()
        st.subheader("Your estimated body metrics")

        a, b, c = st.columns(3)
        a.metric("BMI", nutrition["bmi"])
        b.metric("BMR", f'{nutrition["bmr"]} kcal')
        c.metric("Daily energy estimate", f'{nutrition["tdee"]} kcal')

        st.caption(nutrition["bmi_category"])

        st.subheader("Estimated daily nutrition targets")
        a, b, c = st.columns(3)
        a.metric("Calories", f'{nutrition["calories"]} kcal')
        b.metric("Protein", f'{nutrition["protein"]} g')
        c.metric("Carbohydrates", f'{nutrition["carbs"]} g')

        a, b, c = st.columns(3)
        a.metric("Fat", f'{nutrition["fat"]} g')
        b.metric("Fibre", f'{nutrition["fiber"]} g')
        c.metric("Water starting estimate", f'{nutrition["water"]:.0f} ml')
    else:
        st.info(
            "Complete your profile and select Male or Female to calculate "
            "an estimate using the Mifflin-St Jeor equation. If you prefer "
            "not to specify, the app will use clearly labelled general "
            "placeholder targets instead."
        )

    st.warning(
        "These calculations are intended for generally healthy adults. "
        "Do not use weight-loss or weight-gain targets during pregnancy, "
        "breastfeeding, adolescence, or with medical conditions without "
        "guidance from a qualified healthcare professional."
    )


# ==========================================================
# CURRENT TARGETS
# ==========================================================

nutrition = calculate_nutrition(data["profile"])
if nutrition is None:
    nutrition = fallback_targets()

diet = data["profile"].get("diet", "Vegetarian")


# ==========================================================
# DASHBOARD
# ==========================================================

with tabs[0]:
    st.subheader("🌱 Your daily overview")

    chosen_date = st.date_input("Choose a date", value=today)
    date_key = chosen_date.isoformat()

    records = [
        item for item in data["foods"]
        if item.get("date") == date_key
    ]

    total = daily_totals(records)
    water = float(data["water"].get(date_key, 0) or 0)

    score = (
        round(
            sum(
                {"Healthy": 90, "Moderate": 65, "Occasional": 35}
                .get(item.get("rating"), 65)
                for item in records
            ) / len(records)
        )
        if records else 0
    )

    a, b, c = st.columns(3)
    a.metric("Food balance score", f"{score}/100" if records else "—")
    b.metric("Foods logged", len(records))
    c.metric("Calories logged", f'{total["calories"]:.0f} kcal')

    st.divider()
    st.subheader("📈 Nutrition progress")

    fields = [
        ("Calories", "calories", "kcal"),
        ("Protein", "protein", "g"),
        ("Carbohydrates", "carbs", "g"),
        ("Fat", "fat", "g"),
        ("Fibre", "fiber", "g")
    ]

    for label, field, unit in fields:
        consumed = total[field]
        target = nutrition[field]
        percent = min(1.0, consumed / max(target, 1))

        st.markdown(
            f"**{label}** — {consumed:.1f} / {target:.1f} {unit}"
        )
        st.progress(percent)

    st.markdown(
        f"**Water:** {water:.0f} / {nutrition['water']:.0f} ml"
    )
    st.progress(min(1.0, water / max(nutrition["water"], 1)))

    st.divider()
    st.subheader("💡 Suggestions for your day")

    for tip in generate_suggestions(total, nutrition, diet):
        st.info(tip)

    st.divider()
    st.subheader("💧 Hydration tracker")

    water_amount = st.selectbox(
        "Select water quantity",
        [150, 200, 250, 300, 500, 750],
        format_func=lambda x: f"{x} ml"
    )

    if st.button("＋ Add water", type="primary"):
        data["water"][date_key] = water + water_amount
        try:
            if save_data(data):
                st.success("Water intake saved.")
                st.rerun()
        except Exception as e:
            st.error(f"Water could not be saved: {e}")

    if st.button("Undo selected water quantity"):
        data["water"][date_key] = max(0, water - water_amount)
        try:
            if save_data(data):
                st.rerun()
        except Exception as e:
            st.error(f"Could not update water intake: {e}")

    st.divider()
    st.subheader("🍽️ Meals logged")

    if not records:
        st.info("No foods recorded for this date. Visit Add Food to get started.")
    else:
        for item in records:
            with st.container(border=True):
                st.markdown(
                    f"**{item.get('name', 'Food')}** · "
                    f"{item.get('meal', 'Meal')}"
                )
                st.caption(
                    f"{item.get('quantity', 100)} g · "
                    f"{item.get('calories', 0)} kcal · "
                    f"Protein {item.get('protein', 0)} g · "
                    f"Fibre {item.get('fiber', 0)} g"
                )


# ==========================================================
# ADD FOOD — COMPLETED FOOD ENTRY
# ==========================================================

with tabs[2]:
    st.subheader("＋ Add food to your diary")
    st.write(
        "Search for a food, select your portion and let Nourish "
        "estimate the nutrition automatically."
    )

    st.markdown("### 🔎 Find your food")

    search = st.text_input(
        "Search food",
        placeholder="Example: idli, dosa, paneer, banana, dal..."
    )

    all_foods = sorted(FOOD_DB.keys())

    if search.strip():
        matching_foods = [
            name for name in all_foods
            if search.lower() in name.lower()
        ]
    else:
        matching_foods = all_foods

    favorites = data["settings"].get("favorites", [])
    favorite_matches = [x for x in matching_foods if x in favorites]

    if favorite_matches:
        st.caption("⭐ Your favourite foods")
        st.write(" · ".join(favorite_matches))

    food_options = matching_foods + ["Custom food (enter nutrition manually)"]

    if not matching_foods:
        st.warning("No matching food found. Choose Custom food to add it.")

    selected_food = st.selectbox(
        "Choose food",
        food_options,
        key="food_choice"
    )

    st.markdown("### 🍽️ Meal details")

    with st.form("add_food_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            meal = st.selectbox(
                "Meal",
                [
                    "Breakfast",
                    "Mid-morning",
                    "Lunch",
                    "Evening snack",
                    "Dinner",
                    "Other"
                ]
            )

            food_date = st.date_input(
                "Date consumed",
                value=today
            )

            quantity = st.number_input(
                "Quantity consumed (grams)",
                min_value=1.0,
                max_value=3000.0,
                value=100.0,
                step=10.0
            )

        with col2:
            if selected_food == "Custom food (enter nutrition manually)":
                custom_name = st.text_input(
                    "Food name",
                    placeholder="Enter your food name"
                )

                calories_100 = st.number_input(
                    "Calories per 100 g",
                    min_value=0.0,
                    max_value=1000.0,
                    value=100.0
                )
                protein_100 = st.number_input(
                    "Protein per 100 g",
                    min_value=0.0,
                    max_value=100.0,
                    value=5.0
                )
                carbs_100 = st.number_input(
                    "Carbohydrates per 100 g",
                    min_value=0.0,
                    max_value=100.0,
                    value=15.0
                )
                fat_100 = st.number_input(
                    "Fat per 100 g",
                    min_value=0.0,
                    max_value=100.0,
                    value=2.0
                )
                fiber_100 = st.number_input(
                    "Fibre per 100 g",
                    min_value=0.0,
                    max_value=100.0,
                    value=2.0
                )
            else:
                custom_name = ""
                calories_100 = protein_100 = carbs_100 = 0.0
                fat_100 = fiber_100 = 0.0

                st.info(
                    f"Selected: **{selected_food}**\n\n"
                    "Nutrition values are approximate and based on "
                    "100 g of food."
                )

            note = st.text_input(
                "Optional note",
                placeholder="Example: homemade, less oil, extra vegetables"
            )

        rating = st.selectbox(
            "How would you classify this meal?",
            ["Healthy", "Moderate", "Occasional"]
        )

        favorite = st.checkbox("⭐ Save this food as a favourite")

        add_food = st.form_submit_button(
            "＋ Save food to my diary",
            type="primary",
            use_container_width=True
        )

        if add_food:
            if selected_food == "Custom food (enter nutrition manually)":
                if not custom_name.strip():
                    st.error("Please enter a food name.")
                    st.stop()

                base = {
                    "calories": calories_100,
                    "protein": protein_100,
                    "carbs": carbs_100,
                    "fat": fat_100,
                    "fiber": fiber_100
                }
                food_name = custom_name.strip()
            else:
                base = FOOD_DB[selected_food]
                food_name = selected_food

            multiplier = quantity / 100

            record = {
                "id": str(uuid.uuid4()),
                "name": food_name,
                "meal": meal,
                "date": food_date.isoformat(),
                "quantity": round(quantity, 1),
                "calories": round(base["calories"] * multiplier, 1),
                "protein": round(base["protein"] * multiplier, 1),
                "carbs": round(base["carbs"] * multiplier, 1),
                "fat": round(base["fat"] * multiplier, 1),
                "fiber": round(base["fiber"] * multiplier, 1),
                "rating": rating,
                "note": note.strip(),
                "created_at": datetime.now(TZ).isoformat()
            }

            data["foods"].append(record)

            if favorite and food_name not in favorites:
                favorites.append(food_name)
                data["settings"]["favorites"] = favorites

            try:
                if save_data(data):
                    st.success(
                        f"Successfully added {food_name} "
                        f"({record['calories']:.0f} kcal) to your diary."
                    )
                    st.rerun()
            except Exception as e:
                st.error(f"Food could not be saved: {e}")

    st.divider()
    st.subheader("⚡ Quick food ideas")

    quick_foods = ["Idli", "Plain dosa", "Banana", "Curd", "Boiled egg", "Dal cooked"]

    quick_cols = st.columns(3)
    for index, food_name in enumerate(quick_foods):
        with quick_cols[index % 3]:
            item = FOOD_DB[food_name]
            st.caption(
                f"**{food_name}**\n\n"
                f"{item['calories']} kcal / 100 g"
            )

    st.caption(
        "Food values are estimates. Actual nutrition depends on "
        "ingredients, cooking method, recipe and serving size."
    )


# ==========================================================
# FOOD DIARY / HISTORY
# ==========================================================

with tabs[3]:
    st.subheader("📖 Your food diary")

    if not data["foods"]:
        st.info("Your diary is empty. Add your first food to begin.")
    else:
        history_date = st.date_input(
            "View food records for",
            value=today,
            key="history_date"
        )

        history_records = [
            item for item in data["foods"]
            if item.get("date") == history_date.isoformat()
        ]

        if not history_records:
            st.info("No food records for this date.")
        else:
            history_total = daily_totals(history_records)

            a, b, c = st.columns(3)
            a.metric("Foods", len(history_records))
            b.metric("Calories", f'{history_total["calories"]:.0f} kcal')
            c.metric("Protein", f'{history_total["protein"]:.1f} g')

            for item in reversed(history_records):
                with st.container(border=True):
                    left, right = st.columns([4, 1])

                    with left:
                        st.markdown(
                            f"**{item.get('name', 'Food')}**"
                        )
                        st.caption(
                            f"{item.get('meal', 'Meal')} · "
                            f"{item.get('quantity', 0)} g · "
                            f"{item.get('rating', 'Unrated')}"
                        )
                        st.write(
                            f"Calories: {item.get('calories', 0)} kcal · "
                            f"Protein: {item.get('protein', 0)} g · "
                            f"Carbs: {item.get('carbs', 0)} g · "
                            f"Fat: {item.get('fat', 0)} g · "
                            f"Fibre: {item.get('fiber', 0)} g"
                        )
                        if item.get("note"):
                            st.caption(f"Note: {item['note']}")

                    with right:
                        if st.button(
                            "🗑️ Delete",
                            key=f"delete_{item.get('id')}"
                        ):
                            data["foods"] = [
                                x for x in data["foods"]
                                if x.get("id") != item.get("id")
                            ]
                            try:
                                if save_data(data):
                                    st.success("Food record deleted.")
                                    st.rerun()
                            except Exception as e:
                                st.error(f"Delete failed: {e}")

    st.divider()
    st.subheader("⭐ Saved favourite foods")

    favorites = data["settings"].get("favorites", [])

    if favorites:
        for fav in favorites:
            st.write(f"⭐ {fav}")
    else:
        st.caption("Save a food as a favourite while adding it.")


# ==========================================================
# ANALYTICS AND INSIGHTS
# ==========================================================

with tabs[4]:
    st.subheader("📊 Your nutrition insights")

    if not data["foods"]:
        st.info("Add food records to unlock your nutrition insights.")
    else:
        df = pd.DataFrame(data["foods"])

        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])

        if not df.empty:
            df["day"] = df["date"].dt.date

            start_date = today - timedelta(days=6)
            recent = df[df["day"] >= start_date]

            st.markdown("### Last 7 days")

            if recent.empty:
                st.info("No records in the last 7 days.")
            else:
                daily = recent.groupby("day").agg(
                    calories=("calories", "sum"),
                    protein=("protein", "sum"),
                    fiber=("fiber", "sum"),
                    food_count=("name", "count")
                ).reset_index()

                a, b, c = st.columns(3)
                a.metric(
                    "Average daily calories",
                    f'{daily["calories"].mean():.0f} kcal'
                )
                b.metric(
                    "Average daily protein",
                    f'{daily["protein"].mean():.1f} g'
                )
                c.metric(
                    "Average daily fibre",
                    f'{daily["fiber"].mean():.1f} g'
                )

                st.markdown("#### Daily calorie trend")
                chart_data = daily.set_index("day")[["calories"]]
                st.line_chart(chart_data)

                st.markdown("#### Protein trend")
                st.bar_chart(daily.set_index("day")[["protein"]])

                st.markdown("#### Your most logged foods")
                top_foods = (
                    recent["name"]
                    .value_counts()
                    .head(8)
                    .rename_axis("Food")
                    .reset_index(name="Times logged")
                )
                st.dataframe(
                    top_foods,
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("#### Meal distribution")
                meal_counts = (
                    recent["meal"]
                    .value_counts()
                    .rename_axis("Meal")
                    .reset_index(name="Records")
                )
                st.bar_chart(
                    meal_counts.set_index("Meal")
                )

            st.divider()
            st.markdown("### Your food patterns")

            healthy_count = sum(
                1 for x in data["foods"]
                if x.get("rating") == "Healthy"
            )
            occasional_count = sum(
                1 for x in data["foods"]
                if x.get("rating") == "Occasional"
            )

            a, b, c = st.columns(3)
            a.metric("Total food records", len(data["foods"]))
            b.metric("Healthy-labelled records", healthy_count)
            c.metric("Occasional-labelled records", occasional_count)

            st.caption(
                "These labels are your own meal classifications or "
                "simple logging categories. They are not a clinical "
                "measure of diet quality."
            )


# ==========================================================
# SETTINGS AND BACKUP
# ==========================================================

with tabs[5]:
    st.subheader("⚙️ Settings and data management")

    st.markdown("### 💾 Your data")

    st.write(
        "Your app stores its food diary, profile and water records "
        "in your configured GitHub JSON file."
    )

    export_json = json.dumps(
        data,
        indent=2,
        ensure_ascii=False
    )

    st.download_button(
        "⬇️ Download my complete data backup",
        data=export_json,
        file_name=f"nourish_backup_{today.isoformat()}.json",
        mime="application/json",
        use_container_width=True
    )

    st.divider()
    st.markdown("### ♻️ Restore a JSON backup")

    uploaded_backup = st.file_uploader(
        "Choose a Nourish JSON backup",
        type=["json"]
    )

    confirm_restore = st.checkbox(
        "I understand that restoring will replace the current app data."
    )

    if st.button("Restore backup", type="primary"):
        if uploaded_backup is None:
            st.warning("Please select a JSON backup first.")
        elif not confirm_restore:
            st.warning("Please confirm before restoring.")
        else:
            try:
                restored = json.load(uploaded_backup)
                restored = normalize_data(restored)

                if save_data(restored):
                    st.success("Backup restored successfully.")
                    st.rerun()
            except Exception as e:
                st.error(f"Backup could not be restored: {e}")

    st.divider()
    st.markdown("### 🔐 Storage information")

    cfg = github_config()

    st.write(f"**Repository:** `{cfg['owner']}/{cfg['repo']}`")
    st.write(f"**Branch:** `{cfg['branch']}`")
    st.write(f"**JSON file:** `{cfg['path']}`")

    st.warning(
        "Keep your GitHub token private. Never paste it into this "
        "application's Python source code or share it publicly."
    )

    st.divider()
    st.markdown("### About Nourish")
    st.write(
        "Nourish is a personal food and nutrition logging companion. "
        "Its food values and nutrition targets are estimates, not "
        "medical diagnoses or prescriptions."
    )


# ==========================================================
# FOOTER
# ==========================================================

st.divider()
st.caption(
    "🥑 Nourish · Small daily improvements can build healthier habits."
)
