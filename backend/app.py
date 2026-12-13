
import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from extensions import db

load_dotenv()


def create_app():
    app = Flask(__name__)

    # -----------------------------
    # 1. CORS CONFIGURATION
    # -----------------------------
    frontend_url = os.getenv("FRONTEND_URL")

    allowed_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "https://jalraksha-aj50g55gv-nandhuraj205-3397s-projects.vercel.app",
]

    if frontend_url:
        allowed_origins.append(frontend_url.rstrip("/"))

    CORS(app, origins=allowed_origins)

    # -----------------------------
    # 2. DATABASE CONFIGURATION
    # -----------------------------
    basedir = os.path.abspath(os.path.dirname(__file__))

    database_url = os.getenv("DATABASE_URL")

    if database_url:
        # Production: PostgreSQL (Render)
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://",
                "postgresql+psycopg://",
                1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1
            )

    else:
        # Development: SQLite (Local)
        instance_path = os.path.join(basedir, "instance")
        os.makedirs(instance_path, exist_ok=True)

        database_url = (
            f"sqlite:///{os.path.join(instance_path, 'jalraksha.db')}"
        )

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # -----------------------------
    # 3. SECRET KEY
    # -----------------------------
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    if not app.config["SECRET_KEY"]:
        if os.getenv("RENDER"):
            raise RuntimeError(
                "SECRET_KEY must be configured in Render environment variables."
            )
        app.config["SECRET_KEY"] = "local-development-secret-key"

    # -----------------------------
    # 4. INITIALIZE DATABASE
    # -----------------------------
    db.init_app(app)

    # -----------------------------
    # 5. REGISTER BLUEPRINTS
    # -----------------------------
    from routes.dashboard import dashboard_bp
    from routes.disease import disease_bp
    from routes.chatbot import chatbot_bp
    from routes.alerts import alerts_bp
    from routes.reports import reports_bp

    app.register_blueprint(
        dashboard_bp,
        url_prefix="/api/dashboard"
    )

    app.register_blueprint(
        disease_bp,
        url_prefix="/api/disease"
    )

    app.register_blueprint(
        chatbot_bp,
        url_prefix="/api/chatbot"
    )

    app.register_blueprint(
        alerts_bp,
        url_prefix="/api/alerts"
    )

    app.register_blueprint(
        reports_bp,
        url_prefix="/api/reports"
    )

    # -----------------------------
    # 6. CREATE TABLES AND SEED DATA
    # -----------------------------
    with app.app_context():
        db.create_all()

        from seed_data import seed_if_empty
        seed_if_empty()

    return app


# -----------------------------
# 7. LOCAL DEVELOPMENT
# -----------------------------
if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)

