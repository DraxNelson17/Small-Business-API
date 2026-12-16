import os
from datetime import timedelta


class Config:
    # Override these with environment variables in a real deployment.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-only-change-me-too-please-32b")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///smallbiz.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SWAGGER = {
        "title": "Small Business API",
        "uiversion": 3,
        "specs_route": "/docs/",
    }


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
