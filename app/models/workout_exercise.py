from app.extensions import db
from sqlalchemy.orm import validates
from sqlalchemy import CheckConstraint, UniqueConstraint


class WorkoutExercise(db.Model):
    """
    Join table linking a Workout to an Exercise.
    Stores how the exercise is performed: sets/reps for resistance work,
    duration_seconds for timed/cardio work.
    At least one of (sets, reps, duration_seconds) must be provided.
    """

    __tablename__ = "workout_exercises"

    __table_args__ = (
        # Table constraint: prevent the same exercise being added twice to one workout
        UniqueConstraint("workout_id", "exercise_id", name="uq_workout_exercise"),
        # Table constraint: sets must be a positive integer when provided
        CheckConstraint(
            "sets IS NULL OR sets > 0",
            name="ck_we_sets_positive",
        ),
        # Table constraint: reps must be a positive integer when provided
        CheckConstraint(
            "reps IS NULL OR reps > 0",
            name="ck_we_reps_positive",
        ),
        # Table constraint: duration must be a positive integer when provided
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds > 0",
            name="ck_we_duration_positive",
        ),
        # Table constraint: at least one performance metric must be present
        CheckConstraint(
            "sets IS NOT NULL OR reps IS NOT NULL OR duration_seconds IS NOT NULL",
            name="ck_we_at_least_one_metric",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(
        db.Integer, db.ForeignKey("workouts.id"), nullable=False
    )
    exercise_id = db.Column(
        db.Integer, db.ForeignKey("exercises.id"), nullable=False
    )
    sets = db.Column(db.Integer, nullable=True)
    reps = db.Column(db.Integer, nullable=True)
    duration_seconds = db.Column(db.Integer, nullable=True)

    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    @validates("sets")
    def validate_sets(self, key, value):
        """Sets must be a positive integer when provided."""
        if value is not None and value <= 0:
            raise ValueError("Sets must be a positive integer.")
        return value

    @validates("reps")
    def validate_reps(self, key, value):
        """Reps must be a positive integer when provided."""
        if value is not None and value <= 0:
            raise ValueError("Reps must be a positive integer.")
        return value

    @validates("duration_seconds")
    def validate_duration(self, key, value):
        """Duration must be a positive integer (seconds) when provided."""
        if value is not None and value <= 0:
            raise ValueError("Duration must be a positive number of seconds.")
        return value

    def __repr__(self):
        return (
            f"<WorkoutExercise workout={self.workout_id} exercise={self.exercise_id}>"
        )
