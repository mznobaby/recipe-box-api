from app.config import Config, DevelopmentConfig, TestingConfig, ProductionConfig, make_sqlite_uri
import os
import sqlite3
from datetime import datetime, timedelta

import jwt
from flask import Flask, g, jsonify, request, current_app

from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from functools import wraps
from .extensions import db, migrate, cache, limiter

# Load variables from .env into environment
load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")
DATABASE_PATH = os.environ.get("DATABASE_PATH")

if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET environment variable is required and missing")

if not DATABASE_PATH:
    raise RuntimeError("DATABASE_PATH environment variable is required and missing")

# DATABASE = "recipes.db"

DEBUG = os.environ.get("DEBUG", "false").lower() == "true"


def create_app(config_name="development"):
    app = Flask(__name__)

    app.config["DEBUG"] = DEBUG
    app.config["DATABASE"] = DATABASE_PATH

# Force development config for now
    config_name = "development"

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }

    config_class = config_map.get(config_name, DevelopmentConfig)
    app.config.from_object(config_class)

   # OVERRIDE SQLAlchemy DB to use the same file as sqlite3
    from app.config import make_sqlite_uri
    app.config["SQLALCHEMY_DATABASE_URI"] = make_sqlite_uri(app.config["DATABASE"])

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    print("Using config:", config_name, "DEBUG =", app.config.get("DEBUG"))
    print("Raw sqlite DATABASE =", app.config["DATABASE"])
    print("SQLALCHEMY_DATABASE_URI =", app.config["SQLALCHEMY_DATABASE_URI"])


    # import blueprints AFTER app is created, BEFORE registering them
    from app.routes.auth import auth_bp
    from app.routes.recipes import recipes_bp

    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="")

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    return app