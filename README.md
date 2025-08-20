# Mechanic API (Flask + Swagger UI)

A teaching project that demonstrates **Blueprints**, **Marshmallow validation**, **JWT auth** (python-jose), **rate limiting** (Flask-Limiter), **caching** (Flask-Caching), and **interactive API docs** using **flask-swagger** + **flask-swagger-ui**. It also includes **unittest** coverage for each blueprint.

---

## 1) Setup (macOS)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2) Run the API

```bash
python wsgi.py
```

- API docs: http://127.0.0.1:5000/docs  
- Raw spec: http://127.0.0.1:5000/spec
- Health check: http://127.0.0.1:5000/health

## 3) Quick tour

- `app/__init__.py` – app factory, extensions, Swagger spec + UI at `/spec` + `/docs`
- `app/models.py` – `Customer`, `Mechanic`, `ServiceTicket`
- `app/blueprints/*` – routes + schemas per resource (Customers, Mechanics, Service Tickets)
- `utils/auth.py` – `encode_customer_token()` and `@token_required` decorator
- `app/extensions.py` – SQLAlchemy, Marshmallow, Bcrypt, Limiter, Cache
- `tests/` – one test file per blueprint using `unittest`

## 4) Using the API

1. **Register**  
   `POST /customers/` with JSON: `{ "name": "Jane", "email": "jane@example.com", "password": "secret123" }`
2. **Login** (rate-limited)  
   `POST /customers/login` -> returns `{ token: "Bearer <JWT>", expires_in: 3600 }`
3. **Authenticated calls**  
   Add header: `Authorization: Bearer <JWT>`

## 5) Swagger Documentation

Docs are generated from **YAML docstrings** on each route. Visit **`/docs`** to see them rendered.  
Security is defined globally (BearerAuth) and referenced in protected routes via:

```yaml
security:
  - BearerAuth: []
```

Each POST/PUT defines a `...Payload` in the global `definitions` and uses it in `parameters`.

## 6) Rate Limiting & Caching

- The login route is limited to **5 per minute**.  
- Listing mechanics is **cached for 30s** using `@cache.cached`.

## 7) Run Tests

```bash
python -m unittest discover tests
```

Tests spin up an **in-memory SQLite** database and cover positive + negative paths.

## 8) Project Structure

```
mechanic_api/
├─ app/
│  ├─ blueprints/
│  │  ├─ customers/
│  │  │  ├─ __init__.py
│  │  │  ├─ routes.py
│  │  │  └─ schemas.py
│  │  ├─ mechanics/
│  │  │  ├─ __init__.py
│  │  │  ├─ routes.py
│  │  │  └─ schemas.py
│  │  └─ service_tickets/
│  │     ├─ __init__.py
│  │     ├─ routes.py
│  │     └─ schemas.py
│  ├─ __init__.py
│  ├─ extensions.py
│  └─ models.py
├─ tests/
│  ├─ test_customers.py
│  ├─ test_mechanics.py
│  └─ test_service_tickets.py
├─ utils/
│  └─ auth.py
├─ requirements.txt
├─ wsgi.py
└─ README.md
```

## 9) Notes

- Change `SECRET_KEY` in production.
- Swap SQLite with Postgres/MySQL by updating `SQLALCHEMY_DATABASE_URI`.
- For more granular rate limits, decorate routes with `@limiter.limit("10/minute")`.
