#!/usr/bin/env python3
"""
Populate a single demo account with richer nutrition and wearable history.
"""

from datetime import date, datetime, timedelta
import random

from nutrition import create_app
from nutrition.extensions import db
from nutrition.models import AILog, HealthImport, Meal, MealItem, User


def populate_sample_dashboard():
    """Populate a demo account with representative sample data."""
    app = create_app()

    with app.app_context():
        demo_user = User.query.filter_by(email="john.doe@example.com").first()
        if not demo_user:
            print("Demo account not found. Run populate_dummy_data.py first.")
            return

        demo_user.calorie_goal = 2200
        demo_user.protein_goal = 165
        demo_user.carbs_goal = 275
        demo_user.fat_goal = 75
        demo_user.height = 178.0
        demo_user.weight = 74.0
        demo_user.activity_level = "active"
        demo_user.date_of_birth = date(1993, 4, 18)
        demo_user.set_dietary_preferences(["high_protein"])
        demo_user.set_allergies([])
        demo_user.set_health_goals(["muscle_gain", "improve_energy"])

        Meal.query.filter_by(user_id=demo_user.id).delete()
        HealthImport.query.filter_by(user_id=demo_user.id).delete()
        AILog.query.filter_by(user_id=demo_user.id).delete()

        foods_data = {
            "Grilled Chicken": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6},
            "Brown Rice": {"calories": 111, "protein": 2.6, "carbs": 23, "fat": 0.9},
            "Sweet Potato": {"calories": 86, "protein": 1.6, "carbs": 20, "fat": 0.1},
            "Greek Yogurt": {"calories": 59, "protein": 10, "carbs": 3.6, "fat": 0.4},
            "Eggs": {"calories": 155, "protein": 13, "carbs": 1.1, "fat": 11},
            "Banana": {"calories": 89, "protein": 1.1, "carbs": 23, "fat": 0.3},
            "Spinach": {"calories": 23, "protein": 2.9, "carbs": 3.6, "fat": 0.4},
            "Salmon": {"calories": 208, "protein": 20, "carbs": 0, "fat": 13},
            "Quinoa": {"calories": 120, "protein": 4.4, "carbs": 22, "fat": 1.9},
            "Almonds": {"calories": 579, "protein": 21, "carbs": 22, "fat": 50},
            "Oats": {"calories": 68, "protein": 2.4, "carbs": 12, "fat": 1.4},
            "Avocado": {"calories": 160, "protein": 2, "carbs": 9, "fat": 15},
        }

        meal_templates = {
            "breakfast": [
                ["Oats", "Greek Yogurt", "Banana"],
                ["Eggs", "Spinach", "Avocado"],
                ["Greek Yogurt", "Banana", "Almonds"],
            ],
            "lunch": [
                ["Grilled Chicken", "Brown Rice", "Spinach"],
                ["Salmon", "Quinoa", "Spinach"],
                ["Grilled Chicken", "Sweet Potato", "Avocado"],
            ],
            "dinner": [
                ["Salmon", "Sweet Potato", "Spinach"],
                ["Grilled Chicken", "Quinoa", "Avocado"],
                ["Eggs", "Brown Rice", "Spinach"],
            ],
            "snack": [
                ["Greek Yogurt", "Banana"],
                ["Almonds"],
                ["Avocado"],
            ],
        }

        meals_created = 0
        for days_ago in range(14):
            meal_date = date.today() - timedelta(days=days_ago)

            for meal_type in ["breakfast", "lunch", "dinner", "snack"]:
                if meal_type == "snack" and random.random() > 0.7:
                    continue

                food_items = random.choice(meal_templates[meal_type])
                meal = Meal(
                    user_id=demo_user.id,
                    name=f"{meal_type.title()} - {', '.join(food_items)}",
                    meal_type=meal_type,
                    meal_date=meal_date,
                    created_at=datetime.combine(meal_date, datetime.min.time())
                    + timedelta(hours=get_meal_hour(meal_type), minutes=random.randint(0, 59)),
                )
                db.session.add(meal)
                db.session.flush()

                for food_name in food_items:
                    food_data = foods_data[food_name]
                    serving_size = get_serving_size(food_name, meal_type)
                    quantity = serving_size / 100
                    db.session.add(
                        MealItem(
                            meal_id=meal.id,
                            food_name=food_name,
                            quantity=quantity,
                            unit="100g",
                            calories_per_unit=food_data["calories"],
                            protein_per_unit=food_data["protein"],
                            carbs_per_unit=food_data["carbs"],
                            fat_per_unit=food_data["fat"],
                        )
                    )

                db.session.flush()
                meal.calculate_totals()
                meals_created += 1

        health_points_created = 0
        for days_ago in range(30):
            data_date = date.today() - timedelta(days=days_ago)
            is_weekend = data_date.weekday() >= 5
            base_steps = 6500 if is_weekend else 8500
            steps = base_steps + random.randint(-1500, 3500)

            entries = [
                ("wearable", "steps", steps, "steps"),
                ("wearable", "calories_burned", 1850 + (steps * 0.04) + random.randint(-150, 250), "calories"),
                ("wearable", "heart_rate", random.randint(60, 82), "bpm"),
                ("manual", "weight", 74.0 + random.uniform(-0.5, 0.5), "kg"),
            ]

            for source, import_type, value, unit in entries:
                db.session.add(
                    HealthImport(
                        user_id=demo_user.id,
                        source=source,
                        import_type=import_type,
                        date=data_date,
                        value=value,
                        unit=unit,
                    )
                )
                health_points_created += 1

        ai_responses = [
            "Protein intake has been consistent this week. Consider pairing your evening meal with a higher-fiber side.",
            "Meal timing looks steady. A small recovery snack after activity could improve next-day energy.",
            "Your macro balance is trending in the right direction for performance and recovery.",
            "The combination of lean protein and complex carbohydrates is supporting a stable intake pattern.",
            "Wearable trends suggest good baseline activity. Recovery nutrition looks like the next area to refine.",
        ]

        ai_logs_created = 0
        for _ in range(15):
            db.session.add(
                AILog(
                    user_id=demo_user.id,
                    request_type=random.choice(
                        ["meal_analysis", "coach_tip", "goal_check", "progress_review"]
                    ),
                    prompt="User requested personalized nutrition guidance",
                    response=random.choice(ai_responses),
                    created_at=datetime.now() - timedelta(days=random.randint(0, 14)),
                )
            )
            ai_logs_created += 1

        db.session.commit()

        print(f"Sample dashboard population complete for {demo_user.full_name}.")
        print(f"Meals created: {meals_created}")
        print(f"Health data points created: {health_points_created}")
        print(f"AI interaction logs created: {ai_logs_created}")


def get_meal_hour(meal_type):
    hours = {
        "breakfast": random.randint(7, 9),
        "lunch": random.randint(12, 14),
        "dinner": random.randint(19, 21),
        "snack": random.randint(15, 17),
    }
    return hours.get(meal_type, 12)


def get_serving_size(food_name, meal_type):
    base_sizes = {
        "Brown Rice": 150,
        "Quinoa": 100,
        "Oats": 50,
        "Grilled Chicken": 130,
        "Salmon": 120,
        "Eggs": 100,
        "Broccoli": 100,
        "Spinach": 80,
        "Greek Yogurt": 150,
        "Almonds": 30,
        "Banana": 120,
        "Avocado": 70,
        "Sweet Potato": 150,
    }

    base_size = base_sizes.get(food_name, 100)
    if meal_type == "snack":
        return int(base_size * 0.6)
    if meal_type == "breakfast":
        return int(base_size * 0.8)
    return base_size


if __name__ == "__main__":
    populate_sample_dashboard()
