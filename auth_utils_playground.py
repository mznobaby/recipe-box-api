from auth_utils import hash_password, verify_password

# fake new user password from a form
password_from_form = "My_fake_password_123!"

stored_value = hash_password(password_from_form)
print("What we store in users.password_hash:", stored_value)

print("Correct login attempt:", verify_password(stored_value, "My_fake_password_123!"))
print("Wrong login attempt:", verify_password(stored_value, "wrong-one"))