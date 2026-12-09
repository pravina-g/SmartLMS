from flask import Flask, jsonify

from .config import Config
from .extensions import cors, db, jwt


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.json.sort_keys = False  # keep JSON keys in the order we write them

    db.init_app(app)
    jwt.init_app(app)

    # Same rules as the Java SecurityConfig CORS setup
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": [app.config["FRONTEND_ORIGIN"]]}},
        methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
        supports_credentials=True,
    )

    # Imported here so every model and route is loaded once the app exists
    from .routes.auth_routes import auth_bp
    from .routes.content_routes import content_bp
    from .routes.course_routes import course_bp
    from .routes.enrollment_routes import enrollment_bp
    from .routes.performance_routes import performance_bp
    from .routes.quiz_routes import quiz_bp
    from .routes.recommendation_routes import recommendation_bp
    from .routes.submission_routes import submission_bp
    from .utils.decorators import register_jwt_handlers

    register_jwt_handlers(jwt)
    app.register_blueprint(auth_bp)
    app.register_blueprint(course_bp)
    app.register_blueprint(content_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(submission_bp)
    app.register_blueprint(performance_bp)
    app.register_blueprint(recommendation_bp)
    app.register_blueprint(enrollment_bp)

    @app.get("/")
    def home():
        return jsonify(message="Smart LMS Flask API is running")

    return app