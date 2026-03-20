from flask import Flask
from .routes.etl_routes import etl_bp


def create_app():
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config["UPLOAD_FOLDER"] = "uploads"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max
    app.secret_key = "change-this-in-production"
    app.register_blueprint(etl_bp)
    return app
