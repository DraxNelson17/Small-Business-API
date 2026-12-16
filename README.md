# Small Business API

A REST API for managing customers and products, with JWT authentication, input validation and interactive Swagger docs. Built with Flask.

## Run it

    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python run.py

Then open http://localhost:5000/docs/ for the Swagger UI.

## Try it with curl

    curl -X POST localhost:5000/auth/register -H "Content-Type: application/json" \
         -d '{"email":"owner@shop.com","password":"supersecret1"}'

    curl -X POST localhost:5000/auth/login -H "Content-Type: application/json" \
         -d '{"email":"owner@shop.com","password":"supersecret1"}'

    curl localhost:5000/products -H "Authorization: Bearer <access_token>"

In Swagger UI, click **Authorize** and paste `Bearer <access_token>`.

## Endpoints

| Method | Path | Auth |
|---|---|---|
| POST | /auth/register, /auth/login | no |
| GET, POST | /customers | yes |
| GET, PUT, DELETE | /customers/<id> | yes |
| GET, POST | /products (supports ?q=, ?page=, ?per_page=) | yes |
| GET, PUT, DELETE | /products/<id> | yes |

## Tests

    pytest

## Notes

- Passwords are hashed (never stored in plain text).
- Prices are stored as integer cents to avoid float rounding problems.
- Every error comes back as `{"error": {"status", "message", "details"}}`.
- Set `SECRET_KEY`, `JWT_SECRET_KEY` and `DATABASE_URL` as environment variables before deploying anywhere real.
