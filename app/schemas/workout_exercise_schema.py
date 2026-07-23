from app.extensions import ma
from app.models.workout_exercise import WorkoutExercise
from marshmallow import fields, validate, validates_schema, ValidationError


class WorkoutExerciseSchema(ma.SQLAlchemySchema):
    class Meta:
        model = WorkoutExercise
        load_instance = True

    id = ma.auto_field(dump_only=True)
    workout_id = ma.auto_field(dump_only=True)
    exercise_id = fields.Integer(required=True, load_only=True)
    exercise_name = fields.Method("get_exercise_name", dump_only=True)
    # Schema validation: sets must be a positive integer when provided
    sets = fields.Integer(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=1, error="Sets must be at least 1."),
    )
    # Schema validation: reps must be a positive integer when provided
    reps = fields.Integer(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=1, error="Reps must be at least 1."),
    )
    # Schema validation: duration must be a positive integer when provided
    duration_seconds = fields.Integer(
        load_default=None,
        allow_none=True,
        validate=validate.Range(min=1, error="Duration must be at least 1 second."),
    )

    def get_exercise_name(self, obj):
        return obj.exercise.name if obj.exercise else None

    @validates_schema
    def validate_at_least_one_metric(self, data, **kwargs):
        """At least one of sets, reps, or duration_seconds must be provided."""
        if not any([data.get("sets"), data.get("reps"), data.get("duration_seconds")]):
            raise ValidationError(
                "At least one of sets, reps, or duration_seconds must be provided.",
                field_name="sets",
            )


workout_exercise_schema = WorkoutExerciseSchema()
