from __future__ import annotations

from flask import Flask

from .config import load_settings


def create_app(testing: bool = False) -> Flask:
    settings = load_settings(testing=testing)

    app = Flask(__name__, instance_relative_config=True)
    app.config.update(
        SECRET_KEY=settings.secret_key,
        DATABASE_PATH=settings.database_path,
        GROQ_API_KEY=settings.groq_api_key,
        GROQ_MODEL=settings.groq_model,
        TESTING=testing,
    )

    return app
