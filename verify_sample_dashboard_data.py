#!/usr/bin/env python3
"""
Verify the richer sample dashboard data for the demo account.
"""

from datetime import date

from nutrition import create_app
from nutrition.extensions import db
from nutrition.models import AILog, HealthImport, Meal, User


def verify_sample_dashboard_data():
    """Print a summary of the demo account and its related data."""
    app = create_app()

    with app.app_context():
        demo_user = User.query.filter_by(email="john.doe@example.com").first()
        if not demo_user:
            print("Demo account not found. Run populate_dummy_data.py first.")
            return

        print("=== SAMPLE DASHBOARD DATA ===\n")
        print("PROFILE")
        print(f"Name: {demo_user.full_name}")
        print(f"Email: {demo_user.email}")
        print(f"Goals: {demo_user.calorie_goal} cal, {demo_user.protein_goal}g protein")
        print(f"Physical: {demo_user.height}cm, {demo_user.weight}kg")
        print(f"Activity: {demo_user.activity_level}")
        print(f"Dietary Preferences: {demo_user.get_dietary_preferences()}")
        print(f"Health Goals: {demo_user.get_health_goals()}")

        print("\nRECENT MEALS")
        recent_meals = (
            Meal.query.filter_by(user_id=demo_user.id)
            .order_by(Meal.meal_date.desc(), Meal.created_at.desc())
            .limit(10)
            .all()
        )
        for meal in recent_meals:
            print(
                f"{meal.meal_date} | {meal.meal_type.title()} | "
                f"{meal.total_calories:.0f} cal | {meal.total_protein:.1f}g protein"
            )
            print(f"  {meal.name}")

        today_meals = Meal.query.filter_by(user_id=demo_user.id, meal_date=date.today()).all()
        if today_meals:
            total_cal = sum(meal.total_calories for meal in today_meals)
            total_protein = sum(meal.total_protein for meal in today_meals)
            total_carbs = sum(meal.total_carbs for meal in today_meals)
            total_fat = sum(meal.total_fat for meal in today_meals)

            print("\nTODAY'S NUTRITION")
            print(f"Calories: {total_cal:.0f}/{demo_user.calorie_goal}")
            print(f"Protein: {total_protein:.1f}g/{demo_user.protein_goal}g")
            print(f"Carbs: {total_carbs:.1f}g/{demo_user.carbs_goal}g")
            print(f"Fat: {total_fat:.1f}g/{demo_user.fat_goal}g")

        print("\nHEALTH DATA SUMMARY")
        recent_steps = (
            HealthImport.query.filter_by(user_id=demo_user.id, import_type="steps")
            .order_by(HealthImport.date.desc())
            .limit(7)
            .all()
        )
        if recent_steps:
            avg_steps = sum(item.value for item in recent_steps) / len(recent_steps)
            print(f"Average Steps (7 days): {avg_steps:.0f}")
            print(f"Latest Steps: {recent_steps[0].value:.0f} ({recent_steps[0].date})")

        recent_weight = (
            HealthImport.query.filter_by(user_id=demo_user.id, import_type="weight")
            .order_by(HealthImport.date.desc())
            .first()
        )
        if recent_weight:
            print(f"Current Weight: {recent_weight.value:.1f}kg ({recent_weight.date})")

        health_counts = {}
        health_types = (
            db.session.query(HealthImport.import_type)
            .filter_by(user_id=demo_user.id)
            .distinct()
            .all()
        )
        for health_type in health_types:
            health_counts[health_type[0]] = HealthImport.query.filter_by(
                user_id=demo_user.id, import_type=health_type[0]
            ).count()
        print(f"Health Data Points: {health_counts}")

        print("\nRECENT AI INTERACTIONS")
        recent_ai = (
            AILog.query.filter_by(user_id=demo_user.id)
            .order_by(AILog.created_at.desc())
            .limit(3)
            .all()
        )
        for ai_log in recent_ai:
            print(f"{ai_log.request_type} ({ai_log.created_at.strftime('%Y-%m-%d')}):")
            print(f"  {ai_log.response[:100]}...")

        print("\nSUMMARY STATISTICS")
        print(f"Total Meals: {Meal.query.filter_by(user_id=demo_user.id).count()}")
        print(f"Total Health Data Points: {HealthImport.query.filter_by(user_id=demo_user.id).count()}")
        print(f"Total AI Interactions: {AILog.query.filter_by(user_id=demo_user.id).count()}")


if __name__ == "__main__":
    verify_sample_dashboard_data()
