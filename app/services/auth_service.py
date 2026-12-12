# app/services/auth_service.py

from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import User
from sqlalchemy.exc import IntegrityError

def get_user_by_id(user_id):
    user = User.query.get(user_id)

    if user is None:
        return None

    return {
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "role": user.role,
    }

def register_user(email, username, password):
    password_hash = generate_password_hash(password)

    user = User(
        email=email,
        username=username,
        password_hash=password_hash,
    )
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, "duplicate"

    user_data = {"id": user.id, "email": user.email, "username": user.username}
    return user_data, None