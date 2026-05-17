#!/usr/bin/env python3
"""
Quick smoke test for dashboard API endpoints using the demo account.
"""

from nutrition import create_app
from nutrition.models import User


def test_dashboard_apis():
    """Test the main dashboard API endpoints with Flask's test client."""
    app = create_app()

    with app.app_context():
        demo_user = User.query.filter_by(email="john.doe@example.com").first()
        if not demo_user:
            print("Demo account not found. Run populate_dummy_data.py first.")
            return

        print("=== TESTING DASHBOARD API ENDPOINTS ===\n")
        with app.test_client() as client:
            with client.session_transaction() as session:
                session["_user_id"] = str(demo_user.id)
                session["_fresh"] = True

            for label, url in [
                ("Nutrition Stats", "/dashboard/api/nutrition-stats?days=7"),
                ("Goal Progress", "/dashboard/api/goal-progress"),
                ("Meal Frequency", "/dashboard/api/meal-frequency?days=7"),
                ("Wearable Integration", "/dashboard/api/wearable-integration?days=7"),
                ("Recent Meals", "/meals/api/recent?limit=3"),
            ]:
                response = client.get(url)
                print(f"{label}: {response.status_code}")


if __name__ == "__main__":
    test_dashboard_apis()
