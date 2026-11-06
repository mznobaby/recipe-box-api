# Security baseline - open recipe API (2026-11-06)

- Anonymous GET /recipes -> 200 OK, returns all recipes including is_public: false (e.g. "Secret family hot sauce", id 3).
- Anonymous PATCH /recipes/3 -> 200 OK, updates the title of the secret recipe to "Leaked family hot sauce".
- Anonymous DELETE /recipes/3 -> 204 NO CONTENT, recipe 3 is removed; subsequent GET /recipes/3 returns 404 "recipe not found".
