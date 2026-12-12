from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
import jwt

from app import JWT_SECRET           # or wherever JWT_SECRET now lives
from app.services.recipe_service import create_recipe_for_user
from app.models import User, Recipe, Comment
from flask import current_app
from app.extensions import db
from app.extensions import cache
from app.config import Config
from app.extensions import limiter
import asyncio
import httpx
import time

recipes_bp = Blueprint("recipes", __name__)

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }

def recipe_model_to_dict(recipe: Recipe):
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "owner_id": recipe.owner_id,
    }

@recipes_bp.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

@cache.cached(timeout=30)

@recipes_bp.get("/recipes")
def list_recipes():
    # ORM query: get all recipes ordered by id
    recipes = Recipe.query.order_by(Recipe.id).all()
    return jsonify([recipe_model_to_dict(r) for r in recipes])

@recipes_bp.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    return jsonify(recipe_model_to_dict(recipe))


@recipes_bp.route("/recipes", methods=["POST"])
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

        try:
            recipe = create_recipe_for_user(user_id, title, ingredients, instructions, is_public)
        except IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409

                # clear cached /recipes list now that data changed
        cache.delete_memoized(list_recipes)

        return jsonify(recipe_model_to_dict(recipe)), 201


@limiter.limit("5 per minute")
@recipes_bp.route("/recipes/<int:recipe_id>/comments", methods=["POST"])
def create_comment(recipe_id):
    # 1. Same auth pattern as create_recipe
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

    # 2. Parse body
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    text = data.get("text")
    if not text:
        return jsonify({"error": "text is required"}), 400

    # 3. Look up recipe
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    # 4. Create Comment via ORM
    comment = Comment(text=text, recipe_id=recipe.id, user_id=user_id)
    db.session.add(comment)
    db.session.commit()

    # 5. Shape response
    return jsonify({
        "id": comment.id,
        "text": comment.text,
        "recipe_id": comment.recipe_id,
        "user_id": comment.user_id,
    }), 201


@recipes_bp.get("/recipes/mine")
def list_my_recipes():
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return {"error": "Missing or invalid Authorization header"}, 401

    token = auth_header.split(" ", 1)[1]

    try:
        payload = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return {"error": "Token expired, please log in again"}, 401
    except jwt.InvalidTokenError:
        return {"error": "Invalid token"}, 401

    user_id = payload.get("sub")

    # get the current user
    user = User.query.get(user_id)
    if user is None:
        # token refers to a user that doesn't exist anymore
        return {"error": "User not found"}, 404

    # use the relationship: user.recipes
    recipes = sorted(user.recipes, key=lambda r: r.id)

    return jsonify([recipe_model_to_dict(r) for r in recipes]), 200


@bp.route("/recipes/async-slow")
async def async_slow_recipes():
    base_url = current_app.config["SLOW_SERVICE_BASE_URL"]

    async with httpx.AsyncClient() as client:
        t1 = client.get(f"{base_url}/slow")
        t2 = client.get(f"{base_url}/slow")
        t3 = client.get(f"{base_url}/slow")

        time.sleep(2)

        r1, r2, r3 = await asyncio.gather(t1, t2, t3)

    return jsonify({
        "r1_status": r1.status_code,
        "r2_status": r2.status_code,
        "r3_status": r3.status_code,
    })
