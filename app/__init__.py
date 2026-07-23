from flask import Flask
from config import Config
from app.extensions import db, ma, migrate


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from app.routes.workouts import workouts_bp
    from app.routes.exercises import exercises_bp

    app.register_blueprint(workouts_bp)
    app.register_blueprint(exercises_bp)

    return app
