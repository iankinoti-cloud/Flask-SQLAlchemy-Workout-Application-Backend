from app.extensions import ma
from app.models.workout import Workout
from marshmallow import fields, validate, validates, ValidationError
import datetime


class WorkoutExerciseSummarySchema(ma.Schema):
    """Lightweight nested representation used inside WorkoutSchema."""
    exercise_id = fields.Integer(dump_only=True)
    exercise_name = fields.Method("get_exercise_name")
    sets = fields.Integer(dump_only=True, allow_none=True)
    reps = fields.Integer(dump_only=True, allow_none=True)
    duration_seconds = fields.Integer(dump_only=True, allow_none=True)

    def get_exercise_name(self, obj):
        return obj.exercise.name if obj.exercise else None


class WorkoutSchema(ma.SQLAlchemySchema):
    class Meta:
        model = Workout
        load_instance = True

    id = ma.auto_field(dump_only=True)
    # Schema validation: name is required and must be 1–100 characters
    name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100, error="Name must be between 1 and 100 characters."),
    )
    # Schema validation: notes are optional but capped at 500 characters
    notes = fields.String(
        load_default=None,
        validate=validate.Length(max=500, error="Notes cannot exceed 500 characters."),
        allow_none=True,
    )
    scheduled_date = fields.Date(load_default=None, allow_none=True)
    created_at = fields.DateTime(dump_only=True)
    exercises = fields.List(
        fields.Nested(WorkoutExerciseSummarySchema), attribute="workout_exercises", dump_only=True
    )

    @validates("name")
    def validate_name_not_whitespace(self, value, **kwargs):
        if not value.strip():
            raise ValidationError("Name cannot be blank or whitespace only.")


workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
