"""
HydroNutri AI - Flask Backend
AI-powered nutrition and hydration tracking application
"""

import json
import os
import random
from datetime import date, datetime, timedelta

from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SESSION_SECRET", "hydronutri-secret-2024")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///hydronutri.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ---------------------------------------------------------------------------
# Database Models
# ---------------------------------------------------------------------------

class FoodLog(db.Model):
    __tablename__ = "food_logs"
    id = db.Column(db.Integer, primary_key=True)
    food_name = db.Column(db.String(200), nullable=False)
    calories = db.Column(db.Float, default=0)
    protein = db.Column(db.Float, default=0)
    carbs = db.Column(db.Float, default=0)
    fat = db.Column(db.Float, default=0)
    quantity = db.Column(db.Float, default=1)
    unit = db.Column(db.String(50), default="serving")
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)
    log_date = db.Column(db.Date, default=date.today)


class WaterLog(db.Model):
    __tablename__ = "water_logs"
    id = db.Column(db.Integer, primary_key=True)
    amount_ml = db.Column(db.Float, nullable=False)
    logged_at = db.Column(db.DateTime, default=datetime.utcnow)
    log_date = db.Column(db.Date, default=date.today)


class UserSettings(db.Model):
    __tablename__ = "user_settings"
    id = db.Column(db.Integer, primary_key=True)
    daily_calorie_goal = db.Column(db.Float, default=2000)
    daily_water_goal_ml = db.Column(db.Float, default=2500)
    name = db.Column(db.String(100), default="User")
    age = db.Column(db.Integer, default=25)
    weight_kg = db.Column(db.Float, default=70)
    height_cm = db.Column(db.Float, default=170)
    activity_level = db.Column(db.String(50), default="moderate")
    theme = db.Column(db.String(20), default="dark")


class AnalyticsSnapshot(db.Model):
    __tablename__ = "analytics_snapshots"
    id = db.Column(db.Integer, primary_key=True)
    snap_date = db.Column(db.Date, default=date.today)
    total_calories = db.Column(db.Float, default=0)
    total_water_ml = db.Column(db.Float, default=0)
    calorie_goal = db.Column(db.Float, default=2000)
    water_goal = db.Column(db.Float, default=2500)


# ---------------------------------------------------------------------------
# Built-in food database (calories per 100g or per typical serving)
# ---------------------------------------------------------------------------

FOOD_DATABASE = {
    "egg": {"calories": 78, "protein": 6, "carbs": 0.6, "fat": 5, "unit": "large egg"},
    "eggs": {"calories": 78, "protein": 6, "carbs": 0.6, "fat": 5, "unit": "large egg"},
    "rice": {"calories": 206, "protein": 4.3, "carbs": 45, "fat": 0.4, "unit": "cup cooked"},
    "milk": {"calories": 149, "protein": 8, "carbs": 12, "fat": 8, "unit": "cup"},
    "chicken": {"calories": 335, "protein": 38, "carbs": 0, "fat": 19, "unit": "breast"},
    "chicken breast": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6, "unit": "100g"},
    "bread": {"calories": 79, "protein": 3, "carbs": 15, "fat": 1, "unit": "slice"},
    "banana": {"calories": 105, "protein": 1.3, "carbs": 27, "fat": 0.4, "unit": "medium"},
    "apple": {"calories": 95, "protein": 0.5, "carbs": 25, "fat": 0.3, "unit": "medium"},
    "orange": {"calories": 62, "protein": 1.2, "carbs": 15, "fat": 0.2, "unit": "medium"},
    "salad": {"calories": 20, "protein": 1.5, "carbs": 3, "fat": 0.3, "unit": "cup"},
    "pasta": {"calories": 220, "protein": 8, "carbs": 43, "fat": 1.3, "unit": "cup cooked"},
    "steak": {"calories": 271, "protein": 26, "carbs": 0, "fat": 18, "unit": "100g"},
    "salmon": {"calories": 208, "protein": 20, "carbs": 0, "fat": 13, "unit": "100g"},
    "tuna": {"calories": 116, "protein": 26, "carbs": 0, "fat": 1, "unit": "100g"},
    "oatmeal": {"calories": 158, "protein": 5.5, "carbs": 27, "fat": 3.2, "unit": "cup cooked"},
    "yogurt": {"calories": 100, "protein": 17, "carbs": 6, "fat": 0.7, "unit": "cup"},
    "cheese": {"calories": 113, "protein": 7, "carbs": 0.4, "fat": 9, "unit": "slice"},
    "butter": {"calories": 102, "protein": 0.1, "carbs": 0, "fat": 11.5, "unit": "tbsp"},
    "coffee": {"calories": 2, "protein": 0.3, "carbs": 0, "fat": 0, "unit": "cup"},
    "tea": {"calories": 2, "protein": 0, "carbs": 0.5, "fat": 0, "unit": "cup"},
    "juice": {"calories": 112, "protein": 0.7, "carbs": 26, "fat": 0.5, "unit": "cup"},
    "soda": {"calories": 140, "protein": 0, "carbs": 39, "fat": 0, "unit": "can"},
    "pizza": {"calories": 285, "protein": 12, "carbs": 36, "fat": 10, "unit": "slice"},
    "burger": {"calories": 354, "protein": 20, "carbs": 29, "fat": 17, "unit": "patty"},
    "fries": {"calories": 365, "protein": 4, "carbs": 48, "fat": 17, "unit": "medium serving"},
    "chocolate": {"calories": 150, "protein": 2, "carbs": 17, "fat": 9, "unit": "piece"},
    "nuts": {"calories": 173, "protein": 5, "carbs": 6, "fat": 16, "unit": "oz"},
    "avocado": {"calories": 240, "protein": 3, "carbs": 13, "fat": 22, "unit": "whole"},
    "potato": {"calories": 163, "protein": 4.3, "carbs": 37, "fat": 0.2, "unit": "medium"},
    "broccoli": {"calories": 55, "protein": 3.7, "carbs": 11, "fat": 0.6, "unit": "cup"},
    "spinach": {"calories": 7, "protein": 0.9, "carbs": 1.1, "fat": 0.1, "unit": "cup"},
    "carrot": {"calories": 52, "protein": 1.2, "carbs": 12, "fat": 0.3, "unit": "medium"},
    "tomato": {"calories": 22, "protein": 1.1, "carbs": 4.8, "fat": 0.2, "unit": "medium"},
    "soup": {"calories": 75, "protein": 3, "carbs": 12, "fat": 1.5, "unit": "cup"},
    "sandwich": {"calories": 300, "protein": 15, "carbs": 38, "fat": 10, "unit": "whole"},
    "wrap": {"calories": 310, "protein": 18, "carbs": 35, "fat": 11, "unit": "whole"},
    "cereal": {"calories": 110, "protein": 2.5, "carbs": 23, "fat": 1, "unit": "cup"},
    "pancake": {"calories": 86, "protein": 2.2, "carbs": 11, "fat": 3.7, "unit": "medium"},
    "waffle": {"calories": 218, "protein": 6, "carbs": 25, "fat": 11, "unit": "large"},
    "smoothie": {"calories": 200, "protein": 5, "carbs": 42, "fat": 2, "unit": "cup"},
    "protein shake": {"calories": 150, "protein": 25, "carbs": 7, "fat": 3, "unit": "scoop"},
    "cookie": {"calories": 150, "protein": 2, "carbs": 21, "fat": 7, "unit": "cookie"},
    "cake": {"calories": 352, "protein": 5, "carbs": 51, "fat": 15, "unit": "slice"},
    "ice cream": {"calories": 137, "protein": 2.3, "carbs": 16, "fat": 7, "unit": "scoop"},
}


def parse_food_input(raw_input: str):
    """
    Parse natural language food input like '2 eggs, rice, milk'
    Returns list of dicts with food info and calculated nutrition.
    """
    items = []
    parts = [p.strip() for p in raw_input.lower().replace(" and ", ",").split(",") if p.strip()]

    for part in parts:
        quantity = 1.0
        food_name = part.strip()

        # Extract leading number
        tokens = part.split()
        if tokens:
            try:
                quantity = float(tokens[0])
                food_name = " ".join(tokens[1:]).strip()
            except ValueError:
                food_name = part.strip()

        # Match against food database
        matched = None
        for key in FOOD_DATABASE:
            if key in food_name or food_name in key:
                matched = key
                break

        if matched:
            base = FOOD_DATABASE[matched]
            items.append({
                "food_name": matched.title(),
                "quantity": quantity,
                "unit": base["unit"],
                "calories": round(base["calories"] * quantity, 1),
                "protein": round(base["protein"] * quantity, 1),
                "carbs": round(base["carbs"] * quantity, 1),
                "fat": round(base["fat"] * quantity, 1),
            })
        else:
            # Default unknown food estimate
            items.append({
                "food_name": food_name.title() if food_name else part.title(),
                "quantity": quantity,
                "unit": "serving",
                "calories": round(150 * quantity, 1),
                "protein": 5.0,
                "carbs": 20.0,
                "fat": 5.0,
            })

    return items


def generate_ai_recommendations(total_calories, calorie_goal, total_water, water_goal):
    """Generate AI recommendations based on daily intake."""
    recs = []
    cal_pct = (total_calories / calorie_goal * 100) if calorie_goal else 0
    water_pct = (total_water / water_goal * 100) if water_goal else 0

    # Calorie recommendations
    if cal_pct < 40:
        recs.append({
            "icon": "🥗",
            "title": "Fuel Your Body",
            "text": f"You've only consumed {round(cal_pct)}% of your daily calories. Add balanced meals to reach your goal.",
            "type": "warning",
        })
    elif cal_pct > 110:
        recs.append({
            "icon": "⚡",
            "title": "Calorie Surplus Alert",
            "text": f"You're at {round(cal_pct)}% of your calorie goal. Consider lighter meals for the rest of the day.",
            "type": "danger",
        })
    elif 85 <= cal_pct <= 110:
        recs.append({
            "icon": "✅",
            "title": "Perfect Calorie Balance",
            "text": "You're right on track with your calorie intake. Great work maintaining your goal!",
            "type": "success",
        })
    else:
        recs.append({
            "icon": "📊",
            "title": "Calorie Tracking On Point",
            "text": f"At {round(cal_pct)}% of your calorie goal — keep going to hit your target.",
            "type": "info",
        })

    # Hydration recommendations
    if water_pct < 30:
        recs.append({
            "icon": "💧",
            "title": "Increase Water Intake",
            "text": f"You've only had {round(total_water)}ml of water today. Aim for {int(water_goal - total_water)}ml more to stay hydrated.",
            "type": "danger",
        })
    elif water_pct < 70:
        recs.append({
            "icon": "🌊",
            "title": "Hydration Reminder",
            "text": f"You need {int(water_goal - total_water)}ml more to hit your daily hydration goal. Keep sipping!",
            "type": "warning",
        })
    elif water_pct >= 100:
        recs.append({
            "icon": "🏆",
            "title": "Hydration Goal Achieved!",
            "text": "Excellent! You've reached your daily water intake goal. Your cells thank you!",
            "type": "success",
        })
    else:
        recs.append({
            "icon": "💦",
            "title": "Good Hydration Progress",
            "text": f"You're {round(water_pct)}% hydrated. Just {int(water_goal - total_water)}ml more to hit your goal.",
            "type": "info",
        })

    # Bonus tips
    tips = [
        {"icon": "🥦", "title": "Add More Vegetables", "text": "Vegetables are low in calories but rich in nutrients. Add a side salad or steamed broccoli.", "type": "info"},
        {"icon": "🏃", "title": "Stay Active", "text": "A 30-minute walk burns ~150 calories and boosts your metabolism.", "type": "info"},
        {"icon": "😴", "title": "Rest for Recovery", "text": "Quality sleep supports muscle recovery and metabolic health.", "type": "info"},
        {"icon": "🥜", "title": "Healthy Snack Idea", "text": "Try a handful of nuts or a banana as a nutritious mid-day snack.", "type": "info"},
    ]
    recs.append(random.choice(tips))

    return recs


def get_today_stats():
    """Get today's calorie and water totals."""
    today = date.today()
    settings = UserSettings.query.first()
    if not settings:
        settings = UserSettings()
        db.session.add(settings)
        db.session.commit()

    food_logs = FoodLog.query.filter_by(log_date=today).all()
    water_logs = WaterLog.query.filter_by(log_date=today).all()

    total_calories = sum(f.calories for f in food_logs)
    total_water = sum(w.amount_ml for w in water_logs)
    total_protein = sum(f.protein for f in food_logs)
    total_carbs = sum(f.carbs for f in food_logs)
    total_fat = sum(f.fat for f in food_logs)

    cal_pct = min(round((total_calories / settings.daily_calorie_goal) * 100), 100)
    water_pct = min(round((total_water / settings.daily_water_goal_ml) * 100), 100)

    return {
        "settings": settings,
        "total_calories": round(total_calories, 1),
        "total_water": round(total_water, 1),
        "total_protein": round(total_protein, 1),
        "total_carbs": round(total_carbs, 1),
        "total_fat": round(total_fat, 1),
        "cal_pct": cal_pct,
        "water_pct": water_pct,
        "food_logs": food_logs,
        "water_logs": water_logs,
    }


def get_weekly_data():
    """Fetch last 7 days of calorie and water intake."""
    labels, cal_data, water_data = [], [], []
    for i in range(6, -1, -1):
        d = date.today() - timedelta(days=i)
        food = FoodLog.query.filter_by(log_date=d).all()
        water = WaterLog.query.filter_by(log_date=d).all()
        labels.append(d.strftime("%a"))
        cal_data.append(round(sum(f.calories for f in food), 1))
        water_data.append(round(sum(w.amount_ml for w in water), 1))
    return labels, cal_data, water_data


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return redirect(url_for("dashboard"))


@app.route("/dashboard")
def dashboard():
    stats = get_today_stats()
    recs = generate_ai_recommendations(
        stats["total_calories"],
        stats["settings"].daily_calorie_goal,
        stats["total_water"],
        stats["settings"].daily_water_goal_ml,
    )
    # Recent activity feed (last 5 entries)
    recent_food = FoodLog.query.order_by(FoodLog.logged_at.desc()).limit(5).all()
    recent_water = WaterLog.query.order_by(WaterLog.logged_at.desc()).limit(5).all()
    return render_template(
        "dashboard.html",
        stats=stats,
        recs=recs,
        recent_food=recent_food,
        recent_water=recent_water,
        active_page="dashboard",
    )


@app.route("/nutrition", methods=["GET", "POST"])
def nutrition():
    stats = get_today_stats()
    message = None
    error = None

    if request.method == "POST":
        raw = request.form.get("food_input", "").strip()
        if raw:
            parsed = parse_food_input(raw)
            for item in parsed:
                log = FoodLog(
                    food_name=item["food_name"],
                    calories=item["calories"],
                    protein=item["protein"],
                    carbs=item["carbs"],
                    fat=item["fat"],
                    quantity=item["quantity"],
                    unit=item["unit"],
                    log_date=date.today(),
                )
                db.session.add(log)
            db.session.commit()
            message = f"Logged {len(parsed)} food item(s) successfully!"
            stats = get_today_stats()
        else:
            error = "Please enter at least one food item."

    today_logs = FoodLog.query.filter_by(log_date=date.today()).order_by(FoodLog.logged_at.desc()).all()
    return render_template(
        "nutrition.html",
        stats=stats,
        today_logs=today_logs,
        message=message,
        error=error,
        active_page="nutrition",
    )


@app.route("/nutrition/delete/<int:log_id>", methods=["POST"])
def delete_food_log(log_id):
    log = FoodLog.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    return redirect(url_for("nutrition"))


@app.route("/hydration", methods=["GET", "POST"])
def hydration():
    stats = get_today_stats()
    message = None
    error = None

    if request.method == "POST":
        amount = request.form.get("water_amount")
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
            water_log = WaterLog(amount_ml=amount, log_date=date.today())
            db.session.add(water_log)
            db.session.commit()
            message = f"Logged {int(amount)}ml of water!"
            stats = get_today_stats()
        except (ValueError, TypeError):
            error = "Please enter a valid water amount."

    today_water = WaterLog.query.filter_by(log_date=date.today()).order_by(WaterLog.logged_at.desc()).all()
    return render_template(
        "hydration.html",
        stats=stats,
        today_water=today_water,
        message=message,
        error=error,
        active_page="hydration",
    )


@app.route("/hydration/delete/<int:log_id>", methods=["POST"])
def delete_water_log(log_id):
    log = WaterLog.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    return redirect(url_for("hydration"))


@app.route("/analytics")
def analytics():
    stats = get_today_stats()
    labels, cal_data, water_data = get_weekly_data()

    # Macro breakdown for pie chart
    macro_labels = ["Protein", "Carbohydrates", "Fat"]
    macro_data = [stats["total_protein"], stats["total_carbs"], stats["total_fat"]]

    # Monthly history (last 30 days aggregated by week)
    weekly_labels = ["Week 1", "Week 2", "Week 3", "Week 4"]
    weekly_cal = []
    weekly_water = []
    for week in range(4):
        start = date.today() - timedelta(days=28 - (week * 7))
        end = start + timedelta(days=7)
        food = FoodLog.query.filter(FoodLog.log_date >= start, FoodLog.log_date < end).all()
        water = WaterLog.query.filter(WaterLog.log_date >= start, WaterLog.log_date < end).all()
        weekly_cal.append(round(sum(f.calories for f in food), 1))
        weekly_water.append(round(sum(w.amount_ml for w in water), 1))

    return render_template(
        "analytics.html",
        stats=stats,
        labels=json.dumps(labels),
        cal_data=json.dumps(cal_data),
        water_data=json.dumps(water_data),
        macro_labels=json.dumps(macro_labels),
        macro_data=json.dumps(macro_data),
        weekly_labels=json.dumps(weekly_labels),
        weekly_cal=json.dumps(weekly_cal),
        weekly_water=json.dumps(weekly_water),
        active_page="analytics",
    )


@app.route("/settings", methods=["GET", "POST"])
def settings():
    settings_obj = UserSettings.query.first()
    if not settings_obj:
        settings_obj = UserSettings()
        db.session.add(settings_obj)
        db.session.commit()

    message = None
    if request.method == "POST":
        settings_obj.name = request.form.get("name", settings_obj.name)
        settings_obj.age = int(request.form.get("age", settings_obj.age) or settings_obj.age)
        settings_obj.weight_kg = float(request.form.get("weight_kg", settings_obj.weight_kg) or settings_obj.weight_kg)
        settings_obj.height_cm = float(request.form.get("height_cm", settings_obj.height_cm) or settings_obj.height_cm)
        settings_obj.daily_calorie_goal = float(request.form.get("calorie_goal", settings_obj.daily_calorie_goal) or settings_obj.daily_calorie_goal)
        settings_obj.daily_water_goal_ml = float(request.form.get("water_goal", settings_obj.daily_water_goal_ml) or settings_obj.daily_water_goal_ml)
        settings_obj.activity_level = request.form.get("activity_level", settings_obj.activity_level)
        db.session.commit()
        message = "Settings saved successfully!"

    return render_template("settings.html", s=settings_obj, message=message, active_page="settings")


# API endpoints for dynamic updates
@app.route("/api/today-stats")
def api_today_stats():
    stats = get_today_stats()
    return jsonify({
        "calories": stats["total_calories"],
        "water": stats["total_water"],
        "cal_pct": stats["cal_pct"],
        "water_pct": stats["water_pct"],
        "calorie_goal": stats["settings"].daily_calorie_goal,
        "water_goal": stats["settings"].daily_water_goal_ml,
    })


@app.route("/api/weekly-chart")
def api_weekly_chart():
    labels, cal_data, water_data = get_weekly_data()
    return jsonify({"labels": labels, "calories": cal_data, "water": water_data})


# ---------------------------------------------------------------------------
# App Init
# ---------------------------------------------------------------------------

def seed_demo_data():
    """Seed demo data if the database is empty."""
    if FoodLog.query.count() == 0:
        today = date.today()
        demo_foods = [
            FoodLog(food_name="Oatmeal", calories=158, protein=5.5, carbs=27, fat=3.2, quantity=1, unit="cup cooked", log_date=today - timedelta(days=1)),
            FoodLog(food_name="Banana", calories=105, protein=1.3, carbs=27, fat=0.4, quantity=1, unit="medium", log_date=today - timedelta(days=1)),
            FoodLog(food_name="Chicken Breast", calories=165, protein=31, carbs=0, fat=3.6, quantity=1, unit="100g", log_date=today - timedelta(days=1)),
            FoodLog(food_name="Salad", calories=60, protein=4, carbs=9, fat=1, quantity=2, unit="cup", log_date=today - timedelta(days=1)),
            FoodLog(food_name="Salmon", calories=208, protein=20, carbs=0, fat=13, quantity=1, unit="100g", log_date=today - timedelta(days=2)),
            FoodLog(food_name="Rice", calories=206, protein=4.3, carbs=45, fat=0.4, quantity=1, unit="cup cooked", log_date=today - timedelta(days=2)),
            FoodLog(food_name="Eggs", calories=156, protein=12, carbs=1.2, fat=10, quantity=2, unit="large egg", log_date=today - timedelta(days=3)),
            FoodLog(food_name="Milk", calories=149, protein=8, carbs=12, fat=8, quantity=1, unit="cup", log_date=today - timedelta(days=3)),
        ]
        db.session.bulk_save_objects(demo_foods)

    if WaterLog.query.count() == 0:
        today = date.today()
        demo_water = [
            WaterLog(amount_ml=250, log_date=today - timedelta(days=1)),
            WaterLog(amount_ml=500, log_date=today - timedelta(days=1)),
            WaterLog(amount_ml=350, log_date=today - timedelta(days=1)),
            WaterLog(amount_ml=300, log_date=today - timedelta(days=2)),
            WaterLog(amount_ml=600, log_date=today - timedelta(days=2)),
            WaterLog(amount_ml=400, log_date=today - timedelta(days=3)),
            WaterLog(amount_ml=250, log_date=today - timedelta(days=3)),
            WaterLog(amount_ml=500, log_date=today - timedelta(days=3)),
        ]
        db.session.bulk_save_objects(demo_water)

    if UserSettings.query.count() == 0:
        db.session.add(UserSettings())

    db.session.commit()


# ---------------------------------------------------------------------------
# Jinja2 filters and context processors
# ---------------------------------------------------------------------------

@app.template_filter("from_json")
def from_json_filter(value):
    """Parse a JSON string in templates."""
    return json.loads(value)


@app.context_processor
def inject_globals():
    """Inject global template variables."""
    settings = UserSettings.query.first()
    name = settings.name if settings else "User"
    return {
        "today": date.today().strftime("%B %d, %Y"),
        "user_name": name,
        "user_initial": name[0].upper() if name else "U",
    }


with app.app_context():
    db.create_all()
    seed_demo_data()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
