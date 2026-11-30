# RePlast Lab 2 — implementation procedure

## Recommended order
1. Read `docs/replast-openapi.yaml` and identify paths, methods, request fields, response fields and status codes.
2. Read `app/schemas.py`: these Pydantic classes define the API's data contracts and validation.
3. Read `app/stores.py`: each store is a temporary in-memory repository.
4. Read `app/services.py`: business calculations and state changes belong here, not in route handlers.
5. Read `app/routers/authentication.py`, then `deliveries.py`, `stock_bales.py` and `wallet.py`. These expose the domain operations over HTTP.
6. Read `app/main.py`: it assembles the four modules into one FastAPI application.
7. Run the server and exercise each route in Swagger UI at `/docs`.
8. Run `pytest -q` and inspect the test cases.

## Four domain modules
- Authentication: registration, password verification, bearer-token issue and current-user lookup.
- Deliveries: delivery CRUD and confirm/cancel actions.
- Stock & Bales: inventory overview and bale lifecycle, grouped because bale creation consumes stock.
- Wallet: balance and simulated payout requests.

## Delivery-to-bale business flow
A delivery is created as `PENDING`. Confirmation changes it to `CONFIRMED`, adds its material weights to stock and credits the collector wallet. A bale can only be created if the stock store contains enough of that material; creating it subtracts the corresponding stock. A bale can then be reserved by a recycler.

## Run
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Browse `http://127.0.0.1:8000/docs`. Test with `pytest -q`.

## Scope note
This is one modular FastAPI application, not independently deployed microservices. Data is in memory. The authentication module demonstrates registration and login but does not yet protect business endpoints or enforce roles. Do not add later-lab database, JWT, authorization, distributed services or deployment requirements until the course reaches them.
