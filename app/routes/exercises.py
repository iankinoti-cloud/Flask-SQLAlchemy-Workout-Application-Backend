from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app.extensions import db
from app.models.exercise import Exercise
from app.schemas.exercise_schema import exercise_schema, exercises_schema

exercises_bp = Blueprint("exercises", __name__, url_prefix="/exercises")


@exercises_bp.route("/", methods=["GET"])
def get_exercises():
    """Return all exercises."""
    exercises = Exercise.query.order_by(Exercise.name).all()
    return jsonify(exercises_schema.dump(exercises)), 200


@exercises_bp.route("/<int:exercise_id>", methods=["GET"])
def get_exercise(exercise_id):
    """Return a single exercise by ID."""
    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return jsonify({"error": "Exercise not found."}), 404
    return jsonify(exercise_schema.dump(exercise)), 200


@exercises_bp.route("/", methods=["POST"])
def create_exercise():
    """
    Create a new exercise.
    Body: { name, category, description? }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    try:
        exercise = exercise_schema.load(data, session=db.session)
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 422

    try:
        db.session.add(exercise)
        db.session.commit()
    except Exception as exc:
        db.session.rollback()
        # Surface duplicate-name constraint violations as a clean message
        if "UNIQUE constraint" in str(exc):
            return jsonify({"error": f"An exercise named '{data.get('name')}' already exists."}), 409
        return jsonify({"error": "Could not save exercise.", "detail": str(exc)}), 500

    return jsonify(exercise_schema.dump(exercise)), 201


@exercises_bp.route("/<int:exercise_id>", methods=["DELETE"])
def delete_exercise(exercise_id):
    """Delete an exercise by ID."""
    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return jsonify({"error": "Exercise not found."}), 404

    db.session.delete(exercise)
    db.session.commit()
    return jsonify({"message": f"Exercise '{exercise.name}' deleted."}), 200
