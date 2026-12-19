
import streamlit as st
import requests
import json
import base64
import uuid
import pandas as pd

from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

# ==========================================================
# NOURISH - PERSONALIZED FOOD & NUTRITION TRACKER
# Streamlit + GitHub JSON storage
# ==========================================================

st.set_page_config(
    page_title="Nourish | Food Tracker",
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
    max-width: 1100px;
    padding: 1rem 1rem 3rem;
}

.hero {
    background: linear-gradient(120deg,#123c2b,#27845b);
    padding: 26px;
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

.card {
    background: white;
    padding: 17px;
    border-radius: 16px;
    border: 1px solid #e4eee7;
    margin-bottom: 10px;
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
# GITHUB CONFIGURATION
# ==========================================================

def github_config():

    cfg = st.secrets["github"]

    return {
        "token": cfg["token"],
        "owner": cfg["owner"],
        "repo": cfg["repo"],
        "branch": cfg.get("branch", "main"),
        "path": cfg.get(
            "data_path",
            "data/food_tracker.json"
        )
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
# INITIAL JSON STRUCTURE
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

        "settings": {}
    }


def normalize_data(data):

    if not isinstance(data, dict):
        data = default_data()

    defaults = default_data()

    for key, value in defaults.items():
        if key not in data:
            data[key] = value

    if not isinstance(data["foods"], list):
        data["foods"] = []

    if not isinstance(data["water"], dict):
        data["water"] = {}

    if not isinstance(data["profile"], dict):
        data["profile"] = defaults["profile"]

    if not isinstance(data["settings"], dict):
        data["settings"] = {}

    return data


# ==========================================================
# READ JSON FROM GITHUB
# ==========================================================

def load_data():

    cfg = github_config()

    response = requests.get(
        github_url(cfg),
        headers=github_headers(cfg),
        params={"ref": cfg["branch"]},
        timeout=20
    )

    if response.status_code == 404:

        return default_data(), None

    response.raise_for_status()

    result = response.json()

    content = base64.b64decode(
        result["content"]
    ).decode("utf-8")

    return (
        normalize_data(json.loads(content)),
        result["sha"]
    )


# ==========================================================
# SAVE JSON TO GITHUB
# ==========================================================

def save_data(data):

    cfg = github_config()

    data["updated_at"] = datetime.now(
        TZ
    ).isoformat()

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

    sha = st.session_state.get("github_sha")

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
            "GitHub data changed since loading. "
            "Reload the latest data before saving."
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
# LOAD APPLICATION DATA
# ==========================================================

if "food_data" not in st.session_state:

    try:

        data, sha = load_data()

        st.session_state["food_data"] = data
        st.session_state["github_sha"] = sha

    except Exception as e:

        st.error(f"Storage connection failed: {e}")
        st.stop()


data = st.session_state["food_data"]

today = datetime.now(TZ).date()


# ==========================================================
# PERSONALIZED NUTRITION ENGINE
# ==========================================================

ACTIVITY_FACTORS = {
    "Sedentary": 1.20,
    "Lightly active": 1.375,
    "Moderately active": 1.55,
    "Very active": 1.725,
    "Extra active": 1.90
}


def calculate_nutrition(profile):

    height = float(profile["height_cm"])
    weight = float(profile["weight_kg"])
    age = int(profile["age"])

    sex = profile["sex"]
    activity = profile["activity"]
    goal = profile["goal"]

    if height <= 0 or weight <= 0 or age < 18:
        return None

    # BMI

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

    # Mifflin-St Jeor BMR

    if sex == "Male":
        bmr = (
            10 * weight
            + 6.25 * height
            - 5 * age
            + 5
        )

    elif sex == "Female":
        bmr = (
            10 * weight
            + 6.25 * height
            - 5 * age
            - 161
        )

    else:
        return None

    # Estimated daily expenditure

    tdee = (
        bmr * ACTIVITY_FACTORS[activity]
    )

    # Conservative goal adjustment

    if goal == "Lose weight":

        calories = tdee - 300

    elif goal == "Gain weight":

        calories = tdee + 250

    else:

        calories = tdee

    # Protein target

    protein = weight * 1.4

    # Fat target: approximately 30% calories

    fat = (calories * 0.30) / 9

    # Carbohydrates: remaining calories

    carbs = (
        calories
        - (protein * 4)
        - (fat * 9)
    ) / 4

    carbs = max(0, carbs)

    # Fiber

    fiber = calories * 14 / 1000

    # Hydration starting estimate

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


# ==========================================================
# DAILY NUTRITION TOTALS
# ==========================================================

def daily_totals(records):

    fields = [
        "calories",
        "protein",
        "carbs",
        "fat",
        "fiber"
    ]

    result = {}

    for field in fields:

        result[field] = sum(
            float(item.get(field, 0) or 0)
            for item in records
        )

    return result


# ==========================================================
# PERSONALIZED FOOD SUGGESTIONS
# ==========================================================

def generate_suggestions(total, target):

    suggestions = []

    if total["protein"] < target["protein"] * 0.8:

        suggestions.append(
            "🥚 Protein is below your current target. "
            "Consider dal, chickpeas, paneer, curd, "
            "eggs, tofu or other suitable protein foods."
        )

    if total["fiber"] < target["fiber"] * 0.8:

        suggestions.append(
            "🥦 Increase fiber with vegetables, fruits, "
            "beans, lentils and whole grains."
        )

    if total["fat"] > target["fat"] * 1.2:

        suggestions.append(
            "🥑 Your logged fat intake is above the "
            "estimated target. Review portions and "
            "cooking oils. Remember that unsaturated "
            "fats are valuable too."
        )

    if total["carbs"] > target["carbs"] * 1.2:

        suggestions.append(
            "🌾 Review carbohydrate portions and include "
            "fiber-rich sources such as whole grains, "
            "beans and vegetables."
        )

    if total["calories"] > target["calories"] * 1.15:

        suggestions.append(
            "Your logged calories are above the estimated "
            "daily target. Check portion estimates before "
            "making changes."
        )

    if not suggestions:

        suggestions.append(
            "🌱 Your recorded nutrition is progressing "
            "towards your estimated targets. Keep eating "
            "a varied and balanced diet."
        )

    return suggestions


# ==========================================================
# PROFILE SETUP
# ==========================================================

st.sidebar.title("🥑 Nourish")

if st.sidebar.button("Reload latest GitHub data"):

    st.session_state.pop("food_data", None)
    st.session_state.pop("github_sha", None)

    st.rerun()


tabs = st.tabs([
    "🏠 Dashboard",
    "👤 My Profile",
    "＋ Add Food",
    "📖 History",
    "📊 Analytics",
    "⚙️ Settings"
])


# ==========================================================
# PROFILE
# ==========================================================

with tabs[1]:

    st.subheader("Your body profile")

    st.write(
        "Enter your details to estimate your "
        "personal nutrition requirements."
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

            sex = st.selectbox(
                "Sex used for metabolic equation",
                ["Male", "Female", "Prefer not to specify"],
                index=(
                    ["Male", "Female", "Prefer not to specify"]
                    .index(p.get("sex", "Male"))
                    if p.get("sex") in [
                        "Male", "Female", "Prefer not to specify"
                    ] else 0
                )
            )

        with c2:

            activity = st.selectbox(
                "Activity level",
                list(ACTIVITY_FACTORS.keys()),
                index=list(ACTIVITY_FACTORS.keys()).index(
                    p.get("activity", "Lightly active")
                )
            )

            goal = st.selectbox(
                "Your nutrition goal",
                [
                    "Maintain weight",
                    "Lose weight",
                    "Gain weight"
                ],
                index=[
                    "Maintain weight",
                    "Lose weight",
                    "Gain weight"
                ].index(p.get("goal", "Maintain weight"))
            )

            diet = st.selectbox(
                "Diet preference",
                [
                    "Vegetarian",
                    "Eggetarian",
                    "Vegan",
                    "Non-vegetarian"
                ],
                index=[
                    "Vegetarian",
                    "Eggetarian",
                    "Vegan",
                    "Non-vegetarian"
                ].index(p.get("diet", "Vegetarian"))
            )

        save_profile = st.form_submit_button(
            "Save body profile",
            type="primary",
            use_container_width=True
        )

        if save_profile:

            data["profile"] = {
                "height_cm": height,
                "weight_kg": weight,
                "age": age,
                "sex": sex,
                "activity": activity,
                "goal": goal,
                "diet": diet
            }

            if save_data(data):

                st.success("Your profile was saved.")
                st.rerun()

    nutrition = calculate_nutrition(
        data["profile"]
    )

    if nutrition:

        st.divider()

        st.subheader("Your estimated body metrics")

        a, b, c = st.columns(3)

        a.metric(
            "BMI",
            nutrition["bmi"],
            nutrition["bmi_category"]
        )

        b.metric(
            "BMR",
            f'{nutrition["bmr"]} kcal'
        )

        c.metric(
            "TDEE",
            f'{nutrition["tdee"]} kcal'
        )

        st.subheader("Your daily nutrition targets")

        a, b, c = st.columns(3)

        a.metric(
            "Calories",
            f'{nutrition["calories"]} kcal'
        )

        b.metric(
            "Protein",
            f'{nutrition["protein"]} g'
        )

        c.metric(
            "Carbohydrates",
            f'{nutrition["carbs"]} g'
        )

        a, b, c = st.columns(3)

        a.metric(
            "Fat",
            f'{nutrition["fat"]} g'
        )

        b.metric(
            "Fiber",
            f'{nutrition["fiber"]} g'
        )

        c.metric(
            "Water estimate",
            f'{nutrition["water"]:.0f} ml'
        )

    else:

        st.info(
            "Complete your profile and select Male or Female "
            "for the Mifflin-St Jeor calculation. "
            "If you prefer not to specify, we can use "
            "non-sex-specific targets instead."
        )


# ==========================================================
# CURRENT DAILY TARGETS
# ==========================================================

nutrition = calculate_nutrition(
    data["profile"]
)

# Safe general fallback for an incomplete profile.
# These are placeholders, not personalized prescriptions.

if nutrition is None:

    nutrition = {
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


# ==========================================================
# DASHBOARD
# ==========================================================

with tabs[0]:

    st.subheader("Today's overview")

    chosen_date = st.date_input(
        "Select date",
        value=today
    )

    records = [
        item for item in data["foods"]
        if item.get("date") == chosen_date.isoformat()
    ]

    total = daily_totals(records)

    water = float(
        data["water"].get(
            chosen_date.isoformat(), 0
        )
    )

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

    a.metric("Food score", f"{score}/100" if records else "—")

    b.metric("Meals recorded", len(records))

    c.metric(
        "Calories consumed",
        f'{total["calories"]:.0f} kcal'
    )

    st.divider()

    st.subheader("Your nutrition progress")

    nutrient_fields = [
        ("Calories", "calories", "kcal"),
        ("Protein", "protein", "g"),
        ("Carbohydrates", "carbs", "g"),
        ("Fat", "fat", "g"),
        ("Fiber", "fiber", "g")
    ]

    for label, field, unit in nutrient_fields:

        consumed = total[field]
        target = nutrition[field]

        st.markdown(
            f"**{label}** — "
            f"{consumed:.1f} / {target:.1f} {unit}"
        )

        st.progress(
            min(1.0, consumed / max(target, 1))
        )

    st.markdown(
        f"**Water:** {water:.0f} / "
        f"{nutrition['water']:.0f} ml"
    )

    st.progress(
        min(1.0, water / max(nutrition["water"], 1))
    )

    st.divider()

    st.subheader("🌱 Personalized suggestions")

    for tip in generate_suggestions(
        total, nutrition
    ):

        st.info(tip)

    st.subheader("Water intake")

    amount = st.selectbox(
        "Add water",
        [150, 200, 250, 300, 500, 750],
        format_func=lambda x: f"{x} ml"
    )

    if st.button("＋ Add water"):

        data["water"][chosen_date.isoformat()] = (
            water + amount
        )

        if save_data(data):

            st.success("Water intake saved.")
            st.rerun()

    if st.button("Undo last selected water amount"):

        data["water"][chosen_date.isoformat()] = max(
            0, water - amount
        )

        if save_data(data):
            st.rerun()

    st.divider()

    st.subheader("Today's meals")

    for item in records:

        with st.container(border=True):

            st.markdown(
                f"**{item['name']}** · {item['meal']}"
            )

            st.caption(
                f"{item['rating']} · "
                f"{item['calories']} kcal · "
                f"Protein {item['protein']}g · "
                f"Fiber {item['fiber']}g"
            )


# ==========================================================
# ADD FOOD
# ==========================================================

with tabs[2]:

    st.subheader("Record your food")

    st.caption(
    "Enter approximate nutritional values for "
    "the portion you actually consumed.")
