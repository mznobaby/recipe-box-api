# Endpoints that must never be cached

- POST /login  
  - Depends on current credentials and auth state. Old responses could cause security issues.

- POST /register  
  - Must reflect current validation and uniqueness; caching could give wrong success/failure.

- GET /recipes/mine  
  - Returns current user’s private recipes. Must always show the correct user’s current data.

- Any /me or /profile endpoint  
  - Shows current account info and roles; must always be up to date.

- Any endpoint that returns private, per-user data  
  - Different for each user and often sensitive; caching risks leaking data.