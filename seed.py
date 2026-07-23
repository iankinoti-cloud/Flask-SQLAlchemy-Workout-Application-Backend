"""
Seed the database with sample workouts, exercises, and workout-exercise links.
Run with: pipenv run python seed.py
"""

from app import create_app
from app.extensions import db
from app.models.workout import Workout
from app.models.exercise import Exercise
from app.models.workout_exercise import WorkoutExercise
import datetime

app = create_app()

with app.app_context():
    print("Dropping all tables...")
    db.drop_all()
    print("Creating all tables...")
    db.create_all()

    # --- Exercises ---
    squat = Exercise(name="Barbell Back Squat", category="strength", description="Compound lower-body movement targeting quads, glutes, and hamstrings.")
    deadlift = Exercise(name="Conventional Deadlift", category="strength", description="Full-body pull targeting the posterior chain.")
    bench = Exercise(name="Flat Bench Press", category="strength", description="Horizontal push targeting chest, shoulders, and triceps.")
    run = Exercise(name="Treadmill Run", category="cardio", description="Sustained aerobic effort on a treadmill.")
    plank = Exercise(name="Plank Hold", category="balance", description="Isometric core stability exercise.")
    hip_flex = Exercise(name="Hip Flexor Stretch", category="flexibility", description="Static stretch targeting the hip flexors and quad attachment.")
    pull_up = Exercise(name="Pull-Up", category="strength", description="Vertical pulling movement targeting lats and biceps.")
    row = Exercise(name="Seated Cable Row", category="strength", description="Horizontal pull targeting mid-back and biceps.")

    db.session.add_all([squat, deadlift, bench, run, plank, hip_flex, pull_up, row])
    db.session.commit()
    print(f"Created {Exercise.query.count()} exercises.")

    # --- Workouts ---
    push_day = Workout(
        name="Push Day A",
        notes="Focus on controlled eccentric; rest 3 min between heavy sets.",
        scheduled_date=datetime.date(2026, 7, 25),
    )
    pull_day = Workout(
        name="Pull Day A",
        notes="Superset pull-ups and rows for time efficiency.",
        scheduled_date=datetime.date(2026, 7, 26),
    )
    leg_day = Workout(
        name="Leg Day A",
        notes="Hit depth on squats; brace hard on deadlifts.",
        scheduled_date=datetime.date(2026, 7, 28),
    )
    conditioning = Workout(
        name="Active Recovery & Conditioning",
        notes="Keep heart rate moderate; stretch between cardio bouts.",
    )

    db.session.add_all([push_day, pull_day, leg_day, conditioning])
    db.session.commit()
    print(f"Created {Workout.query.count()} workouts.")

    # --- WorkoutExercises ---
    links = [
        # Push Day
        WorkoutExercise(workout_id=push_day.id, exercise_id=bench.id, sets=4, reps=8),
        WorkoutExercise(workout_id=push_day.id, exercise_id=plank.id, sets=3, duration_seconds=60),
        # Pull Day
        WorkoutExercise(workout_id=pull_day.id, exercise_id=pull_up.id, sets=4, reps=6),
        WorkoutExercise(workout_id=pull_day.id, exercise_id=row.id, sets=3, reps=12),
        WorkoutExercise(workout_id=pull_day.id, exercise_id=deadlift.id, sets=3, reps=5),
        # Leg Day
        WorkoutExercise(workout_id=leg_day.id, exercise_id=squat.id, sets=4, reps=5),
        WorkoutExercise(workout_id=leg_day.id, exercise_id=deadlift.id, sets=3, reps=3),
        WorkoutExercise(workout_id=leg_day.id, exercise_id=hip_flex.id, duration_seconds=90),
        # Conditioning
        WorkoutExercise(workout_id=conditioning.id, exercise_id=run.id, duration_seconds=1200),
        WorkoutExercise(workout_id=conditioning.id, exercise_id=plank.id, sets=3, duration_seconds=45),
        WorkoutExercise(workout_id=conditioning.id, exercise_id=hip_flex.id, duration_seconds=60),
    ]

    db.session.add_all(links)
    db.session.commit()
    print(f"Created {WorkoutExercise.query.count()} workout-exercise links.")
    print("Seed complete.")
