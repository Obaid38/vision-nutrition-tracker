# Vision Nutrition Tracker

Computer vision based meal logging and wearable health tracking built with Flask.

## 1. Problem

This project solves a common gap in personal health tooling: meal tracking is often manual, disconnected from daily activity data, and too slow to maintain. The application combines meal photo uploads, nutrition estimation, goal tracking, AI generated coaching feedback, and wearable style health summaries in one workflow.

## 2. Architecture

The application uses a standard Flask application factory with modular blueprints for authentication, dashboard analytics, meal management, wearable ingestion, and API endpoints. SQLAlchemy models represent users, meals, meal items, AI interaction logs, and imported health metrics.

Meal analysis follows a two stage path. First, an uploaded image is stored locally and passed to the food vision service. That service attempts an OpenAI vision request for structured food detection and nutrition estimation. If the external call is unavailable, it falls back to a deterministic mock food database so the rest of the workflow remains testable.

Analytics are computed on demand from normalized meal and health import records. The dashboard endpoints aggregate daily macros, progress toward user goals, meal frequency patterns, and time series wearable summaries. The coaching layer builds user context from recent meals and preference data, then requests concise guidance from an LLM or returns mock responses when no API key is configured.

Wearable support is intentionally simple. The codebase includes Apple Health style import handling, a sample wearable service for synthetic activity data, and a dedicated UI for testing health data flows without requiring production credentials.

## 3. Tech Stack

| Area | Technology |
| --- | --- |
| Language | Python 3 |
| Web framework | Flask |
| ORM | Flask SQLAlchemy, SQLAlchemy |
| Migrations | Flask Migrate, Alembic |
| Forms and CSRF | Flask WTF |
| Authentication | Flask Login |
| Rate limiting | Flask Limiter |
| Caching | Flask Caching |
| Database | SQLite by default, configurable via `DATABASE_URL` |
| Computer vision path | OpenAI vision model API with local fallback |
| Image handling | Pillow |
| Frontend | Jinja templates, HTML, CSS, vanilla JavaScript |
| PWA support | Web manifest, service worker |

## 4. Project Structure

```text
.
├── app.py
├── config.py
├── config.example.py
├── requirements.txt
├── migrations/
├── nutrition/
│   ├── __init__.py
│   ├── controllers/
│   ├── forms/
│   ├── models/
│   ├── services/
│   ├── static/
│   └── templates/
├── populate_dummy_data.py
├── populate_sample_dashboard_data.py
├── verify_data.py
├── verify_sample_dashboard_data.py
└── dummy.xml
```

## 5. Setup

1. Create a virtual environment.

```bash
python -m venv .venv
```

2. Activate it.

```bash
.venv\Scripts\activate
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Create your local environment file.

```bash
copy .env.example .env
```

5. Start the application.

```bash
python app.py
```

6. Optionally generate demo data.

```bash
python populate_dummy_data.py
python populate_sample_dashboard_data.py
```

## 6. Configuration

Runtime configuration lives in `config.py`. A commit safe reference version is included in `config.example.py`.

Environment variables:

1. `SECRET_KEY`
   Used for Flask session signing and CSRF protection.
2. `DATABASE_URL`
   Defaults to `sqlite:///nutrition.db` when not set.
3. `OPENAI_API_KEY`
   Enables the computer vision and coaching API paths.
4. `FITBIT_CLIENT_ID`
   Reserved for future wearable OAuth work.
5. `FITBIT_CLIENT_SECRET`
   Reserved for future wearable OAuth work.
6. `FLASK_ENV`
   Controls secure cookie behavior.
7. `CACHE_TYPE`
   Controls Flask Caching backend selection.

## 7. Data Model

1. `User`
   Stores account data, nutrition goals, preferences, privacy settings, and profile information.
2. `Meal`
   Stores a meal event, image reference, totals, and timestamps.
3. `MealItem`
   Stores item level nutrition details that roll up into meal totals.
4. `HealthImport`
   Stores time series health metrics such as steps, calories burned, sleep, heart rate, and manual entries.
5. `AILog`
   Stores prompt and response history for generated coaching output.

## 8. API Reference

The project exposes JSON endpoints for dashboard and coaching workflows.

1. `GET /dashboard/api/nutrition-stats`
   Returns daily macro totals and aggregate trend statistics for a selected period.
2. `GET /dashboard/api/goal-progress`
   Returns current intake versus user macro goals.
3. `GET /dashboard/api/meal-frequency`
   Returns meal type counts and hourly distribution data.
4. `GET /dashboard/api/wearable-integration`
   Returns normalized wearable and manual health metrics for the selected period.
5. `GET /dashboard/api/export-data`
   Returns meal history data in JSON or flattened CSV friendly form.
6. `POST /api/analyze`
   Requests AI feedback for a specific meal.
7. `POST /api/coach`
   Requests daily, weekly, or goal focused coaching output.
8. `GET /meals/api/recent`
   Returns recent meals for dashboard widgets.
9. `POST /meals/api/search-food`
   Performs a local food search against the mock nutrition catalog.

## 9. Adapting The Project

The codebase is easy to adapt to other health or food tracking scenarios.

1. Replace the local food catalog in `nutrition/services/food_vision.py` with a production nutrition source.
2. Point `DATABASE_URL` to PostgreSQL or another supported database for multi user deployment.
3. Replace the sample wearable logic with OAuth based connectors or batch imports from a real device platform.
4. Extend the AI prompt construction in `nutrition/services/ai_coach.py` to support domain specific coaching rules.
5. Swap the meal image analysis prompt for a different computer vision classification task if you want to use the same pipeline for fitness meals, grocery logging, or clinical diet workflows.

## 10. Security Notes

This repository is prepared for public source control. Real secrets, runtime databases, uploaded images, local environments, and generated artifacts are excluded from version control. The app includes password hashing, CSRF protection, login session handling, and rate limiting, but it should still be reviewed before production deployment.

## 11. Interesting Engineering Decisions

1. The meal analysis workflow separates image understanding from nutrition persistence, which keeps the database schema stable even when the vision prompt changes.
2. The fallback path for vision and coaching allows the UI and downstream analytics to be exercised without external API access.
3. Dashboard analytics are exposed as dedicated endpoints rather than mixed directly into templates, which makes the front end easier to refresh asynchronously.
4. The wearable layer uses one normalized import model for multiple data sources, reducing downstream charting complexity.

## 12. License

MIT
