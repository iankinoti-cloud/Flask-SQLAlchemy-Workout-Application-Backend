# Workout Tracker API

A RESTful backend API for personal trainers to manage workouts and reusable exercises. Built with Flask, SQLAlchemy, Flask-Migrate, and Marshmallow.

---

## Project Description

The API allows trainers to:
- Create and manage reusable **exercises** (strength, cardio, flexibility, mobility, balance)
- Create and manage **workouts** that group exercises together
- Add an exercise to a workout with performance details (sets/reps for resistance work, duration for timed/cardio work)

Validation is enforced at three layers: **table constraints** (database-level), **model validations** (SQLAlchemy `@validates`), and **schema validations** (Marshmallow field validators and cross-field checks).

---

## Installation

### Prerequisites
- Python 3.10+
- `pipenv` (`pip install pipenv`)

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/iankinoti-cloud/Flask-SQLAlchemy-Workout-Application-Backend.git
cd Flask-SQLAlchemy-Workout-Application-Backend

# 2. Install dependencies
pipenv install

# 3. Activate the virtual environment
pipenv shell

# 4. Initialize and run database migrations
flask db upgrade

# 5. Seed the database with sample data
python seed.py
```

---

## Running the App

```bash
flask run
```

The server starts at `http://127.0.0.1:5000` by default.

---

## Endpoints

### Exercises

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/exercises/` | Return all exercises, ordered by name |
| `GET` | `/exercises/<id>` | Return a single exercise by ID |
| `POST` | `/exercises/` | Create a new exercise |
| `DELETE` | `/exercises/<id>` | Delete an exercise by ID |

#### POST `/exercises/` — Request Body

```json
{
  "name": "Barbell Back Squat",
  "category": "strength",
  "description": "Optional description"
}
```

- `name` (required): 1–100 characters, must be unique
- `category` (required): one of `strength`, `cardio`, `flexibility`, `mobility`, `balance`
- `description` (optional): free text

---

### Workouts

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/workouts/` | Return all workouts with their exercises, newest first |
| `GET` | `/workouts/<id>` | Return a single workout with its exercises |
| `POST` | `/workouts/` | Create a new workout |
| `DELETE` | `/workouts/<id>` | Delete a workout and all its exercise associations |
| `POST` | `/workouts/<id>/exercises` | Add an exercise to a workout |

#### POST `/workouts/` — Request Body

```json
{
  "name": "Push Day A",
  "notes": "Optional session notes",
  "scheduled_date": "2026-07-25"
}
```

- `name` (required): 1–100 characters
- `notes` (optional): up to 500 characters
- `scheduled_date` (optional): ISO date string `YYYY-MM-DD`

#### POST `/workouts/<id>/exercises` — Request Body

```json
{
  "exercise_id": 1,
  "sets": 4,
  "reps": 8,
  "duration_seconds": null
}
```

- `exercise_id` (required): ID of an existing exercise
- At least one of `sets`, `reps`, or `duration_seconds` must be provided
- `sets`, `reps`, `duration_seconds` must be positive integers when provided
- An exercise can only be added to a workout once

---

## Validation Summary

### Table Constraints
- `exercises.name`: `NOT NULL`, `UNIQUE`, non-empty after trim
- `exercises.category`: `NOT NULL`, restricted to allowed values via `CHECK`
- `workouts.name`: `NOT NULL`, non-empty after trim via `CHECK`
- `workout_exercises.sets`, `.reps`, `.duration_seconds`: `CHECK > 0` individually
- `workout_exercises`: `CHECK` that at least one metric is non-null
- `workout_exercises`: `UNIQUE(workout_id, exercise_id)` prevents duplicate links

### Model Validations (`@validates`)
- `Workout.name`: stripped, non-empty, max 100 chars
- `Workout.notes`: max 500 chars
- `Exercise.name`: stripped, non-empty, max 100 chars
- `Exercise.category`: must be in `ALLOWED_CATEGORIES`
- `WorkoutExercise.sets/reps/duration_seconds`: each must be positive when set

### Schema Validations (Marshmallow)
- `name` fields: `Length(min=1, max=100)` + whitespace-only check
- `category`: `OneOf(ALLOWED_CATEGORIES)`
- `notes`: `Length(max=500)`
- `sets/reps/duration_seconds`: `Range(min=1)` each
- Cross-field: `@validates_schema` ensures at least one metric is present on WorkoutExercise
