

## Public contract and acceptance list

Internal structure may change.  
Public API contract (paths, methods, auth rules, status codes, response shapes) must stay the same.

1. POST /login
   - Auth: no token required
   - Body: JSON with username and password
   - On success:
       - Status: 200
       - Response: JSON with fields: token, role, username
   - On wrong credentials:
       - Status: 400
       - Response: JSON error message (login failed)

2. PATCH /recipes/<id>
   - Auth: requires `Authorization: Bearer <valid JWT>`
   - Permissions: caller must be recipe owner or have role `"admin"`
   - Body: JSON with any of: `title`, `ingredients`, `instructions`, `is_public`

   - On success:
       - Status: 200
       - Response: JSON of the updated recipe (via `recipe_to_dict`)

   - If Authorization header missing or not `"Bearer ..."`:
       - Status: 401
       - Response: `{"error": "Missing or invalid Authorization header"}`

   - If token expired:
       - Status: 401
       - Response: `{"error": "Token expired, please log in again"}`

   - If token invalid:
       - Status: 401
       - Response: `{"error": "Invalid token"}`

   - If recipe not found:
       - Status: 404
       - Response: `{"error": "recipe not found"}`

   - If body is missing / not JSON:
       - Status: 400
       - Response: `{"error": "a JSON body is required"}`

   - If no updatable fields provided:
       - Status: 400
       - Response: `{"error": "nothing to update"}`

   - If title conflict:
       - Status: 409
       - Response: `{"error": "a recipe with that title already exists"}`

3. POST /register
   - Auth: no token required
   - Body: JSON with fields: email, username, password

   - On success:
       - Status: 201
       - Response: JSON with fields: id, email, username

   - If body is missing / not JSON:
       - Status: 400
       - Response: {"error": "a JSON body is required"}

   - If email, username, or password is missing:
       - Status: 400
       - Response: {"error": "email, username, and password are required"}

   - If email or username already exists:
       - Status: 409
       - Response: {"error": "email or username already in use"}

4. GET /recipes
   - Auth: no token required
   - On success:
       - Status: 200
       - Response: JSON array of recipes, each recipe as produced by recipe_to_dict
         (e.g. includes id, title, and other recipe fields)

5. GET /recipes/<id>
   - Auth: no token required

   - On success (recipe exists):
       - Status: 200
       - Response: JSON of the recipe (via recipe_to_dict)

   - If recipe not found:
       - Status: 404
       - Response: {"error": "recipe not found"}

6. POST /recipes
   - Auth: requires Authorization: Bearer <valid JWT>
   - Body: JSON with fields:
       - title (required)
       - instructions (required)
       - ingredients (optional)
       - is_public (optional, defaults to true)

   - On success:
       - Status: 201
       - Response: JSON of the newly created recipe (via recipe_to_dict)

   - If Authorization header missing or not "Bearer ...":
       - Status: 401
       - Response: {"error": "Missing or invalid Authorization header"}

   - If token expired:
       - Status: 401
       - Response: {"error": "Token expired, please log in again"}

   - If token invalid:
       - Status: 401
       - Response: {"error": "Invalid token"}

   - If body is missing / not JSON:
       - Status: 400
       - Response: {"error": "a JSON body is required"}

   - If title or instructions are missing:
       - Status: 400
       - Response: {"error": "title and instructions are required"}

   - If a recipe with that title already exists:
       - Status: 409
       - Response: {"error": "a recipe with that title already exists"}

7. DELETE /recipes/<id>
   - Auth: requires Authorization: Bearer <valid JWT> (handled by @token_required)
   - Permissions: caller must be recipe owner or have role "admin"

   - On success:
       - Status: 204
       - Response: empty body

   - If recipe not found:
       - Status: 404
       - Response: {"error": "recipe not found"}

   - If user is authenticated but not owner/admin:
       - Status: 403
       - Response: {"error": "forbidden"}

   - Auth-related errors are handled by token_required:
       - Missing/invalid Authorization header:
           - Status: 401
           - Response: {"error": "Missing or invalid Authorization header"}
       - Expired token:
           - Status: 401
           - Response: {"error": "Token has expired"}
       - Invalid token:
           - Status: 401
           - Response: {"error": "Invalid token"}

Scaling behavior for POST /recipes/<id>/comments
Protection: @limiter.limit("5 per minute") on the endpoint.
Risk protected: prevents one user (or bot) from spamming a huge number of comments in a short time, which could overload the API or flood a recipe with junk.
Trade‑off: a real user can only post 5 comments per minute; if they type faster, they’ll get temporarily blocked, but the system and other users stay safer and more stable.

Total acceptance items: 8