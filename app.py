"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import os
import sqlite3
from datetime import datetime, timedelta

import jwt
from flask import Flask, g, jsonify, request

from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from functools import wraps

# Load variables from .env into environment
load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")


DATABASE = "recipes.db"

app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


@app.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@app.get("/recipes")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@app.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        # attach user info for later use
        g.current_user = {
            "id": payload.get("user_id"),
            "role": payload.get("role"),
        }

        return f(*args, **kwargs)

    return decorated


@app.route("/recipes", methods=["POST"])
def create_recipe():
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        return {"error": "Missing or invalid Authorization header"}, 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return {"error": "Token expired, please log in again"}, 401
    except jwt.InvalidTokenError:
        return {"error": "Invalid token"}, 401

    user_id = payload.get("sub")

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    title = data.get("title")
    ingredients = data.get("ingredients")
    instructions = data.get("instructions")
    is_public = data.get("is_public", True)

    if not title or not instructions:
        return jsonify({"error": "title and instructions are required"}), 400

    db = get_db()
    try:
        cur = db.execute(
            """
            INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                title,
                ingredients,
                instructions,
                1 if is_public else 0,
                user_id,
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    # fetch the created row so we can return it
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?",
        (cur.lastrowid,),
    ).fetchone()

    return jsonify(recipe_to_dict(row)), 201


@app.post("/register")
def register():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    email = data.get("email")
    username = data.get("username")
    password = data.get("password")

    if not email or not username or not password:
        return jsonify({"error": "email, username, and password are required"}), 400

    password_hash = generate_password_hash(password)

    db = get_db()
    try:
        cur = db.execute(
            """
            INSERT INTO users (email, username, password_hash)
            VALUES (?, ?, ?)
            """,
            (email, username, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        # could be duplicate email OR username
        return jsonify({"error": "email or username already in use"}), 409

    user_id = cur.lastrowid
    return jsonify({"id": user_id, "email": email, "username": username}), 201


@app.post("/login")
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    db = get_db()
    user = db.execute(
        "SELECT id, email, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    # Generic failure: user not found OR password mismatch
    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    # Build the JWT payload, now including role
    payload = {
        "sub": str(user["id"]),  # user id as string
        "role": user["role"],    #<-- new
        "exp": datetime.utcnow() + timedelta(minutes=20),  # expires in 20 minutes
    }

    # Encode/sign the token using the payload
    token = jwt.encode(
        payload,
        JWT_SECRET,
        algorithm="HS256",
    )

    # Success: return identity info AND the token
    return jsonify(
        {
            "id": user["id"],
            "email": user["email"],
            "username": user["username"],
            "role": user["role"],   #optional but often useful
            "token": token,
        }
    ), 200


@app.patch("/recipes/<int:recipe_id>")
def update_recipe(recipe_id):
    # 1. Authenticate: get user from token
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token expired, please log in again"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401

    current_user_id = payload.get("sub")
    current_user_role = payload.get("role")

    db = get_db()

    # 2. Load the recipe and check ownership
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    is_owner = str(recipe["owner_id"]) == str(current_user_id)
    is_admin = current_user_role == "admin"

    if not (is_owner or is_admin):
        # Authenticated but not allowed to modify this resource
        return jsonify({"error": "forbidden"}), 403

    # 3. Existing update logic
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400

    values.append(recipe_id)

    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    if cur.rowcount == 0:
        # This shouldn't normally happen now that we already loaded the recipe,
        # but keep it to be safe.
        return jsonify({"error": "recipe not found"}), 404

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))

@app.delete("/recipes/<int:recipe_id>")
@token_required
def delete_recipe(recipe_id):
    db = get_db()

    # 1. Load the recipe
    recipe = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    # 2. Ownership / admin check using g
    current_user_id = g.current_user["id"]
    current_user_role = g.current_user["role"]

    is_owner = str(recipe["owner_id"]) == str(current_user_id)
    is_admin = current_user_role == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "forbidden"}), 403

    # 3. Delete
    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()

    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404

    return "", 204

if __name__ == "__main__":
    app.run(debug=True)
