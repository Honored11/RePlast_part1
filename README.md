# RePlast API — Lab learning foundation

## Project purpose
RePlast records plastic deliveries at buy-back points, calculates their XAF value, updates stock after confirmation, groups available stock into bales, tracks collector wallet balances and simulates payout requests. It also includes a basic authentication module for account registration and login.

## Architecture: four independently runnable microservices
The default deployment consists of four FastAPI processes. Each service owns its API routes and in-memory state; the deliveries service calls the inventory and wallet services over HTTP when a delivery is confirmed. There is no API gateway, so clients call the service that owns each endpoint directly.

```text
                    +---------------------+
                    | Deliveries :8002    |
                    +----------+----------+
                               |
                    internal HTTP calls
                       /             \
         +-------------v--+       +---v---------------+
         | Inventory :8003|       | Wallet :8004      |
         +----------------+       +------------------+

         +---------------------+
         | Authentication :8001|
         +---------------------+
```

### The four services
1. **Authentication** (`app/microservices/authentication.py`): register an account, verify login credentials, issue a random bearer token and return the signed-in user's profile. Passwords are stored as PBKDF2 hashes, not plain text. Roles are recorded as profile data; role-based permission checks are not yet applied to business routes.

2. **Deliveries** (`app/microservices/deliveries.py`): create, list, retrieve, replace, delete, confirm and cancel plastic deliveries. The public spelling `/deleveries` is intentionally preserved. Confirmations call internal inventory and wallet endpoints; operation IDs make retries safe from duplicate credits or stock additions.

3. **Inventory** (`app/microservices/inventory.py`): stock is the available material inventory; bale operations are colocated because creating a bale consumes stock.

4. **Wallet** (`app/microservices/wallet.py`): read a collector's balance and submit a simulated payout request.

`app.main:app` remains as a legacy single-process composition for existing tests and backwards compatibility. Run the four entry points above for the microservice deployment.

## How the code is organized
- `app/microservices/`: independent FastAPI entry points for the four services.

- `app/routers/`: defines HTTP endpoints, parameters, status codes and error responses.

- `app/schemas.py`: Pydantic request/response models; validates incoming data and controls returned fields.

- `app/stores.py`: in-memory repositories for users, sessions, deliveries, stock, bales and wallets.

- `app/services.py`: business rules such as pricing, delivery confirmation, stock changes and wallet credits.

- `app/main.py`: legacy single-process application retained for compatibility and tests.

- `docs/replast-openapi.yaml`: human-maintained API contract; FastAPI also generates interactive OpenAPI docs from route declarations.

- `tests/`: automated checks for the API.

## Frameworks and libraries
- Python 3.13 — programming language.
- FastAPI — REST endpoints, dependency injection and generated API documentation.
- Pydantic v2 — request validation and response serialization.
- Uvicorn — runs the ASGI application locally.
- pytest + HTTPX — automated API tests.
- Python standard library — password hashing (PBKDF2), secure random session tokens, UUIDs and timestamps.

## API endpoints
Each service uses the same `/api/v1` prefix on its own port:

### Authentication — `http://127.0.0.1:8001/api/v1`
- `POST /auth/register` — create a user account (`full_name`, `email`, `password`, `role`).
- `POST /auth/login` — verify credentials and return a bearer token.
- `GET /auth/me` — return current user; requires `Authorization: Bearer <token>`.

Roles accepted: `COLLECTOR`, `OPERATOR`, `RECYCLER`, `ADMIN`. The current version stores roles but does not yet enforce role-based access to delivery, stock, bale or wallet operations.

### Deliveries — `http://127.0.0.1:8002/api/v1`
- `GET /deleveries` — list with `limit` and `offset`.
- `POST /deleveries` — record a pending delivery.
- `GET /deleveries/{delivery_id}` — retrieve one.
- `PUT /deleveries/{delivery_id}` — replace a pending delivery.
- `DELETE /deleveries/{delivery_id}` — delete.
- `POST /deleveries/{delivery_id}/confirm` — confirm once; adds material to stock and credits wallet.
- `POST /deleveries/{delivery_id}/cancel` — cancel a pending delivery.

### Inventory — `http://127.0.0.1:8003/api/v1`
- `GET /stock` — list stock by buy-back point and material.
- `GET /bales` — list bales.
- `POST /bales` — create a bale, subtracting its weight from stock.
- `GET /bales/{bale_id}` — retrieve a bale.
- `PUT /bales/{bale_id}` — replace an available bale.
- `DELETE /bales/{bale_id}` — delete a bale.
- `POST /bales/{bale_id}/reserve?recycler_id=<uuid>` — reserve a bale for a recycler.

### Wallet — `http://127.0.0.1:8004/api/v1`
- `GET /wallets/{collector_id}` — view balance and payout history.
- `POST /wallets/{collector_id}/payouts` — request a simulated payout.

## Procedure: how a normal RePlast transaction works
1. A user creates an account through `POST /auth/register`.
2. The user logs in through `POST /auth/login`; the API verifies the password hash and returns a bearer token.
3. An operator records a collector's delivery using `POST /deleveries`. The API validates material types and positive weights.
4. The server calculates total weight and amount using its configured XAF/kg prices. The client cannot choose the price or total. The delivery remains `PENDING`.
5. The operator confirms the delivery using `/deleveries/{id}/confirm`. The service changes its status to `CONFIRMED`, adds each material weight to stock and credits the collector's wallet once.
6. An authorized business user (permission enforcement is not yet implemented) checks `GET /stock`.
7. A bale is created using `POST /bales`. The service first checks that enough stock exists, subtracts the bale weight and creates an `AVAILABLE` bale.
8. A recycler can be recorded as reserving the bale through `/bales/{id}/reserve`.
9. The collector can check the wallet and submit a simulated payout request.

## Install and run on Windows PowerShell
For detailed instructions to run each service in its own terminal, see [MICROSERVICES_README.md](./MICROSERVICES_README.md).

From the project root, create and activate a Python 3.13 environment, then install dependencies:
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start each service in a separate terminal from the project root (activate the environment in each terminal):
```powershell
python -m uvicorn app.microservices.authentication:app --reload --host 127.0.0.1 --port 8001
python -m uvicorn app.microservices.deliveries:app --reload --host 127.0.0.1 --port 8002
python -m uvicorn app.microservices.inventory:app --reload --host 127.0.0.1 --port 8003
python -m uvicorn app.microservices.wallet:app --reload --host 127.0.0.1 --port 8004
```

Each service has its own Swagger UI at `/docs` on its port. The deliveries service defaults to inventory at `http://127.0.0.1:8003` and wallet at `http://127.0.0.1:8004`; override these with `INVENTORY_SERVICE_URL` and `WALLET_SERVICE_URL` when deploying elsewhere.

## Run tests
In another terminal, activate the environment and run:
```powershell
pytest -q
```

## Lab-scope and security warning
This remains a learning prototype with in-memory data. Each service's data disappears when that process restarts. The authentication service is a basic demonstration: tokens are opaque in-memory bearer tokens and have no expiry or refresh flow. It is **not production-ready**. Business endpoints are not yet protected by login or role-based authorization. Internal inventory and wallet endpoints must be restricted to trusted service-to-service traffic before deployment outside a local learning environment. Persistent storage, token expiry/JWT, role permissions, production service discovery and real payment integration are future work.
