from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.workout import Workout
from app.models.exercise import Exercise
from app.models.workout_exercise import WorkoutExercise
from app.schemas.workout_schema import workout_schema, workouts_schema
from app.schemas.workout_exercise_schema import workout_exercise_schema

workouts_bp = Blueprint("workouts", __name__, url_prefix="/workouts")


@workouts_bp.route("/", methods=["GET"])
def get_workouts():
    """Return all workouts with their associated exercises."""
    workouts = Workout.query.order_by(Workout.created_at.desc()).all()
    return jsonify(workouts_schema.dump(workouts)), 200


@workouts_bp.route("/<int:workout_id>", methods=["GET"])
def get_workout(workout_id):
    """Return a single workout with all its exercises."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": "Workout not found."}), 404
    return jsonify(workout_schema.dump(workout)), 200


@workouts_bp.route("/", methods=["POST"])
def create_workout():
    """
    Create a new workout.
    Body: { name, notes?, scheduled_date? }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    try:
        workout = workout_schema.load(data, session=db.session)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    try:
        db.session.add(workout)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        return jsonify({"error": "Could not save workout.", "detail": str(exc)}), 500

    return jsonify(workout_schema.dump(workout)), 201


@workouts_bp.route("/<int:workout_id>", methods=["DELETE"])
def delete_workout(workout_id):
    """Delete a workout and all its exercise associations by ID."""
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": "Workout not found."}), 404

    db.session.delete(workout)
    db.session.commit()
    return jsonify({"message": f"Workout '{workout.name}' deleted."}), 200


@workouts_bp.route("/<int:workout_id>/exercises", methods=["POST"])
def add_exercise_to_workout(workout_id):
    """
    Add an exercise to a workout with performance details.
    Body: { exercise_id, sets?, reps?, duration_seconds? }
    At least one of sets, reps, or duration_seconds is required.
    """
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return jsonify({"error": "Workout not found."}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    # Validate that the referenced exercise exists before schema load
    exercise_id = data.get("exercise_id")
    if not exercise_id:
        return jsonify({"errors": {"exercise_id": ["exercise_id is required."]}}), 422

    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return jsonify({"error": f"Exercise with id {exercise_id} not found."}), 404

    try:
        we = workout_exercise_schema.load(data, session=db.session)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    we.workout_id = workout_id

    try:
        db.session.add(we)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": f"'{exercise.name}' is already part of this workout."
        }), 409

    return jsonify(workout_exercise_schema.dump(we)), 201
