from app.extensions import db
from app.models import Recipe
from app.models import User, Recipe

def create_recipe_for_user(user_id, title, ingredients, instructions, is_public):
    owner = User.query.get(user_id)

    recipe = Recipe(
        title=title,
        ingredients=ingredients,
        instructions=instructions,
        is_public=1 if is_public else 0,
        owner=owner,
    )

    db.session.add(recipe)
    db.session.commit()

    return recipe