from app.extensions import ma
from app.models.exercise import Exercise, ALLOWED_CATEGORIES
from marshmallow import fields, validate, validates, ValidationError, post_load


class ExerciseSchema(ma.SQLAlchemySchema):
    class Meta:
        model = Exercise
        load_instance = True

    id = ma.auto_field(dump_only=True)
    # Schema validation: name is required and must be 1–100 non-whitespace characters
    name = fields.String(
        required=True,
        validate=validate.Length(min=1, max=100, error="Name must be between 1 and 100 characters."),
    )
    # Schema validation: category must be one of the allowed enum values
    category = fields.String(
        required=True,
        validate=validate.OneOf(
            ALLOWED_CATEGORIES,
            error=f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}.",
        ),
    )
    description = fields.String(load_default=None)
    created_workouts = fields.Method("get_workout_count", dump_only=True)

    def get_workout_count(self, obj):
        return len(obj.workout_exercises)

    @validates("name")
    def validate_name_not_whitespace(self, value, **kwargs):
        if not value.strip():
            raise ValidationError("Name cannot be blank or whitespace only.")


exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
