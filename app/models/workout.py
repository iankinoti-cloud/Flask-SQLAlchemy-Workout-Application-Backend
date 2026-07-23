from app.extensions import db
from sqlalchemy.orm import validates
from sqlalchemy import CheckConstraint
import datetime


class Workout(db.Model):
    """A named workout session that groups one or more exercises."""

    __tablename__ = "workouts"

    __table_args__ = (
        # Table constraint: name must be non-empty after trimming whitespace
        CheckConstraint("length(trim(name)) > 0", name="ck_workout_name_nonempty"),
        # Table constraint: scheduled_date must be a valid-looking value when set
        CheckConstraint(
            "scheduled_date IS NULL OR scheduled_date >= '2000-01-01'",
            name="ck_workout_date_reasonable",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    scheduled_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, nullable=False)

    workout_exercises = db.relationship(
        "WorkoutExercise", back_populates="workout", cascade="all, delete-orphan"
    )

    @validates("name")
    def validate_name(self, key, value):
        """Name must be a non-empty string within 100 characters."""
        if not value or not value.strip():
            raise ValueError("Workout name cannot be blank.")
        if len(value.strip()) > 100:
            raise ValueError("Workout name cannot exceed 100 characters.")
        return value.strip()

    @validates("notes")
    def validate_notes(self, key, value):
        """Notes are optional but cannot exceed 500 characters when provided."""
        if value is not None and len(value) > 500:
            raise ValueError("Notes cannot exceed 500 characters.")
        return value

    def __repr__(self):
        return f"<Workout id={self.id} name={self.name!r}>"
