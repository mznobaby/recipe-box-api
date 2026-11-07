from werkzeug.security import generate_password_hash, check_password_hash

# Don't use a real password here
password = "test-password-123"

hash_value = generate_password_hash(password)
print("Stored hash:", hash_value)

print("Correct candidate matches:", check_password_hash(hash_value, "test-password-123"))
print("Wrong candidate matches:", check_password_hash(hash_value, "wrong-password"))