import sqlite3
from werkzeug.security import generate_password_hash

DB_NAME = "recipes.db"

def main():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    # 1. Run schema.sql to create tables
    with open("schema.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    # 2. Seed users if table is empty
    cur = conn.execute("SELECT COUNT(*) AS count FROM users")
    count = cur.fetchone()["count"]
    if count == 0:
        conn.execute(
            "INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)",
            ("alice@example.com", "alice", generate_password_hash("correcthorse")),
        )
        conn.execute(
            "INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)",
            ("bob@example.com", "bob", generate_password_hash("hunter2")),
        )
        conn.commit()
        print("Seeded users: alice / correcthorse, bob / hunter2")
    else:
        print("Users already seeded")

    # 3. Seed recipes if table is empty
    cur = conn.execute("SELECT COUNT(*) AS count FROM recipes")
    count = cur.fetchone()["count"]
    if count == 0:
        # Get user ids
        alice_id = conn.execute(
            "SELECT id FROM users WHERE username = ?", ("alice",)
        ).fetchone()["id"]
        bob_id = conn.execute(
            "SELECT id FROM users WHERE username = ?", ("bob",)
        ).fetchone()["id"]

        conn.execute(
            """
            INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("Alice Pancakes", "flour, eggs, milk", "mix and fry", 1, alice_id),
        )
        conn.execute(
            """
            INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("Bob Salad", "lettuce, tomato", "chop and toss", 1, bob_id),
        )
        conn.commit()
        print("Seeded 2 recipes.")
    else:
        print("Recipes already seeded")

    conn.close()

if __name__ == "__main__":
    main()