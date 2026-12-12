import os
def make_sqlite_uri(db_path: str) -> str:
    # Use a relative SQLite URI: sqlite:///filename.db
    return f"sqlite:///{db_path}"

class Config:
    TESTING = False
    DATABASE = "recipes.db"  # shared default (can be overridden)

    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60

    SQLALCHEMY_DATABASE_URI = make_sqlite_uri(DATABASE)

class DevelopmentConfig(Config):
    DEBUG = True

class TestingConfig(Config):
    TESTING = True
    DEBUG = False
    DATABASE = "recipes-test.db"
    JWT_SECRET = "test-secret-key"
    SQLALCHEMY_DATABASE_URI = make_sqlite_uri(DATABASE)

class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "recipes-prod.db"
    SQLALCHEMY_DATABASE_URI = make_sqlite_uri(DATABASE)
