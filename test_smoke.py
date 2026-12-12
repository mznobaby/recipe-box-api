import json
from app import create_app, get_db

def count_users():
    db = get_db()
    cur = db.execute("SELECT COUNT(*) AS count FROM users")
    return cur.fetchone()["count"]

dev_app = create_app("development")
test_app = create_app("testing")

# DEV before
with dev_app.app_context():
    print("DEV users before:", count_users())

# TEST setup (create tables once)
with test_app.app_context():
    print("Testing DB:", test_app.config["DATABASE"])
    print("Testing JWT_SECRET:", repr(test_app.config.get("JWT_SECRET")))
    db = get_db()
    with open("schema.sql", "r", encoding="utf-8") as f:
        db.executescript(f.read())
    db.commit()

client = test_app.test_client()

# register
register_resp = client.post(
    "/register",
    data=json.dumps({
        "email": "testuser@example.com",
        "username": "testuser",
        "password": "testpass123",
    }),
    content_type="application/json",
)
print("Register status:", register_resp.status_code)
print("Register body:", register_resp.get_data(as_text=True))

# login
login_resp = client.post(
    "/login",
    data=json.dumps({
        "username": "testuser",
        "password": "testpass123",
    }),
    content_type="application/json",
)
print("Login status:", login_resp.status_code)
print("Login body:", login_resp.get_data(as_text=True))

# TEST after
with test_app.app_context():
    print("TEST users after:", count_users())

# DEV after
with dev_app.app_context():
    print("DEV users after:", count_users())