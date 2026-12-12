from flask import Blueprint
from flask import request, jsonify, current_app
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timedelta
import jwt
from app.services.auth_service import register_user, get_user_by_id
from app.models import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "a JSON body is required"}), 400

        email = data.get("email")
        username = data.get("username")
        password = data.get("password")

        if not email or not username or not password:
            return jsonify({"error": "email, username, and password are required"}), 400

        user, error = register_user(email, username, password)

        if error == "duplicate":
            return jsonify({"error": "email or username already in use"}), 409

        return jsonify({"id": user["id"], "email": email, "username": username}), 201


@auth_bp.post("/login")
def login():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "a JSON body is required"}), 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400

        user = User.query.filter_by(username=username).first()

        # Generic failure: user not found OR password mismatch
        if user is None or not check_password_hash(user.password_hash, password):
            return jsonify({"error": "Invalid credentials"}), 401

        payload = {
            "sub": str(user.id),  # user id as string
            "role": user.role,
            "exp": datetime.utcnow() + timedelta(minutes=20),
        }
        
        token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")

        return jsonify(
            {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "role": user.role,
                "token": token,
            }
        ), 200


@auth_bp.get("/me")
def get_me():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401

    token = auth_header.split(" ", 1)[1]

    try:
        secret = current_app.config["JWT_SECRET"]
        payload = jwt.decode(token, secret, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token has expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401

    user_id = payload.get("sub")
    if user_id is None:
        return jsonify({"error": "Invalid token"}), 401

    user = get_user_by_id(user_id)

    if user is None:
        return jsonify({"error": "user not found"}), 404

    return jsonify(user), 200