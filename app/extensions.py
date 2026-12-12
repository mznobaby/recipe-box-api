# app/extensions.py

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_caching import Cache  # NEW
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# This is the module-level extension object.
# It is NOT bound to any specific Flask app yet.
db = SQLAlchemy()
migrate = Migrate()
cache = Cache()  # NEW
limiter = Limiter(key_func=get_remote_address)