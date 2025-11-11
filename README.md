## Fintech API (FastAPI + SQLite)

A complete REST API for a fintech application supporting users, accounts, transactions, cards, and loans. Built with FastAPI, SQLAlchemy, and SQLite.

### Features
- User registration, login (JWT), and profile
- Accounts: create, details, balance
- Transactions: transfer (atomic), deposit, withdraw, history with pagination
- Cards: issue and fetch details
- Loans: apply and fetch details (monthly payment calculation)
- Input validation with Pydantic
- Proper error handling and status codes
- Basic in-memory rate limiting for sensitive operations
- Auto API docs at `/docs` and `/redoc`

### Tech Stack
- Python 3.10+
- FastAPI
- SQLite3
- SQLAlchemy
- Pydantic
- JWT (PyJWT)

### Project Structure
```
app/
  __init__.py
  main.py
  config.py
  database.py
  models.py
  schemas.py
  security.py
  dependencies.py
  routers/
    users.py
    accounts.py
    transactions.py
    cards.py
    loans.py
  utils/
    rate_limit.py
scripts/
  init_db.py
requirements.txt
```

### Setup
1) Create a virtual environment and install deps:
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Initialize the database:
```bash
python scripts/init_db.py
```

3) Run the server:
```bash
uvicorn app.main:app --reload
```

4) Open API docs:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Environment Variables (optional)
- `APP_NAME` (default: Fintech API)
- `SQLITE_DB_PATH` (default: ./fintech.db)
- `JWT_SECRET_KEY` (change in production)
- `ACCESS_TOKEN_EXPIRE_MINUTES` (default: 60)
- `RATE_LIMIT_WINDOW_SECONDS` (default: 60)
- `RATE_LIMIT_MAX_REQUESTS` (default: 20)

### API Overview
Base path: `/api`

Users:
- POST `/api/users/register` — register
- POST `/api/users/login` — login (OAuth2 password flow, returns JWT)
- GET `/api/users/{user_id}` — get own profile (requires Bearer token)

Accounts:
- POST `/api/accounts` — create account (Bearer)
- GET `/api/accounts/{account_id}` — account details (Bearer)
- GET `/api/accounts/{account_id}/balance` — balance (Bearer)

Transactions:
- POST `/api/transactions/transfer` — transfer funds (Bearer)
- POST `/api/transactions/deposit` — deposit funds (Bearer)
- POST `/api/transactions/withdraw` — withdraw funds (Bearer)
- GET `/api/transactions/{account_id}/history?limit=20&offset=0` — pagination (Bearer)

Cards:
- POST `/api/cards` — issue card (Bearer)
- GET `/api/cards/{card_id}` — card details (Bearer)

Loans:
- POST `/api/loans/apply` — apply for loan (Bearer)
- GET `/api/loans/{loan_id}` — loan details (Bearer)

### Example Requests (curl)
Register:
```bash
curl -X POST http://127.0.0.1:8000/api/users/register \
  -H "Content-Type: application/json" \
  -d '{ "email":"alice@example.com","password":"Secret123!","full_name":"Alice","phone":"1234567890" }'
```

Login:
```bash
curl -X POST http://127.0.0.1:8000/api/users/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=alice@example.com&password=Secret123!"
```

Create account:
```bash
curl -X POST http://127.0.0.1:8000/api/accounts \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "account_type": "savings", "currency": "USD" }'
```

Deposit:
```bash
curl -X POST http://127.0.0.1:8000/api/transactions/deposit \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "account_id": 1, "amount": "100.00", "description":"Initial deposit" }'
```

Transfer:
```bash
curl -X POST http://127.0.0.1:8000/api/transactions/transfer \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "from_account_id": 1, "to_account_id": 2, "amount": "25.00", "description":"Payment" }'
```

Transaction history:
```bash
curl -X GET "http://127.0.0.1:8000/api/transactions/1/history?limit=10&offset=0" \
  -H "Authorization: Bearer <TOKEN>"
```

Issue card:
```bash
curl -X POST http://127.0.0.1:8000/api/cards \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{ "account_id": 1, "card_type": "debit" }'
```

Apply loan:
```bash
curl -X POST http://127.0.0.1:8000/api/loans/apply \
  -H "Authorization: Bearer <TOKEN)" \
  -H "Content-Type: application/json" \
  -d '{ "amount":"1000.00","interest_rate":"12.00","term_months":12 }'
```

### Notes
- This demo uses in-memory rate limiting; restart resets counters.
- For production, store secrets securely and use a real rate limiter/cache.
- SQLite concurrency is limited; for production use Postgres/MySQL.


