from app.extensions import db
from sqlalchemy.orm import validates
from sqlalchemy import CheckConstraint

ALLOWED_CATEGORIES = ("strength", "cardio", "flexibility", "mobility", "balance")


class Exercise(db.Model):
    """Reusable exercise that can be added to any number of workouts."""

    __tablename__ = "exercises"

    __table_args__ = (
        # Table constraint: name must be non-empty
        CheckConstraint("length(trim(name)) > 0", name="ck_exercise_name_nonempty"),
        # Table constraint: category restricted to known values
        CheckConstraint(
            "category IN ('strength', 'cardio', 'flexibility', 'mobility', 'balance')",
            name="ck_exercise_category_valid",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)

    workout_exercises = db.relationship(
        "WorkoutExercise", back_populates="exercise", cascade="all, delete-orphan"
    )

    @validates("name")
    def validate_name(self, key, value):
        """Name must be a non-empty string within 100 characters."""
        if not value or not value.strip():
            raise ValueError("Exercise name cannot be blank.")
        if len(value.strip()) > 100:
            raise ValueError("Exercise name cannot exceed 100 characters.")
        return value.strip()

    @validates("category")
    def validate_category(self, key, value):
        """Category must be one of the predefined exercise types."""
        if value not in ALLOWED_CATEGORIES:
            raise ValueError(
                f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}."
            )
        return value

    def __repr__(self):
        return f"<Exercise id={self.id} name={self.name!r} category={self.category}>"
