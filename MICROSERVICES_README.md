# Running the RePlast microservices

This guide explains how to start each service independently on Windows using PowerShell. Run each service in its own terminal window.

## 1. Prepare the project environment

Open PowerShell and change to the project root:

```powershell
cd C:\Users\Smiley\Desktop\RePlast_part1\RePlast_part1
```

Create a Python 3.13 virtual environment and install the project dependencies. Do this once:

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

In PowerShell, activate the environment with `.\venv\Scripts\Activate.ps1` (including the leading `.\`). If script execution is blocked, allow it for the current terminal session and try again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 2. Start the services

For **each** service below, open a separate PowerShell terminal, change to the project root, activate the environment, and run that service's command. Keep the terminal open while using the service.

### Authentication — port 8001

```powershell
cd C:\Users\Smiley\Desktop\RePlast_part1\RePlast_part1
.\venv\Scripts\Activate.ps1
python -m uvicorn app.microservices.authentication:app --reload --host 127.0.0.1 --port 8001
```

Swagger UI: <http://127.0.0.1:8001/docs>

### Deliveries — port 8002

```powershell
cd C:\Users\Smiley\Desktop\RePlast_part1\RePlast_part1
.\venv\Scripts\Activate.ps1
python -m uvicorn app.microservices.deliveries:app --reload --host 127.0.0.1 --port 8002
```

Swagger UI: <http://127.0.0.1:8002/docs>

When confirming a delivery, this service calls the Inventory and Wallet services. Start those services too; otherwise confirmation returns HTTP 503. Their default addresses are `http://127.0.0.1:8003` and `http://127.0.0.1:8004`. To use different addresses, set these variables in the **Deliveries terminal** before starting it:

```powershell
$env:INVENTORY_SERVICE_URL = "http://127.0.0.1:8003"
$env:WALLET_SERVICE_URL = "http://127.0.0.1:8004"
```

### Inventory (stock and bales) — port 8003

```powershell
cd C:\Users\Smiley\Desktop\RePlast_part1\RePlast_part1
.\venv\Scripts\Activate.ps1
python -m uvicorn app.microservices.inventory:app --reload --host 127.0.0.1 --port 8003
```

Swagger UI: <http://127.0.0.1:8003/docs>

### Wallet — port 8004

```powershell
cd C:\Users\Smiley\Desktop\RePlast_part1\RePlast_part1
.\venv\Scripts\Activate.ps1
python -m uvicorn app.microservices.wallet:app --reload --host 127.0.0.1 --port 8004
```

Swagger UI: <http://127.0.0.1:8004/docs>

## 3. Check service health

With the four services running, open a fifth PowerShell terminal and run:

```powershell
foreach ($port in 8001..8004) {
    Invoke-RestMethod "http://127.0.0.1:$port/health"
}
```

Each service also has an interactive API page at its `/docs` URL above. The API paths are grouped by service:

| Service | API base URL |
| --- | --- |
| Authentication | `http://127.0.0.1:8001/api/v1` |
| Deliveries | `http://127.0.0.1:8002/api/v1` |
| Inventory | `http://127.0.0.1:8003/api/v1` |
| Wallet | `http://127.0.0.1:8004/api/v1` |

Press **Ctrl+C** in a service's terminal to stop that service.

## Notes

- Start Inventory and Wallet before confirming deliveries.
- Each service has its own in-memory data. That data is lost when its process stops or restarts.
- `app.main:app` is the legacy single-process application; use the four `app.microservices.*:app` entry points above to run the microservice setup.
- This is a local learning project, not a production deployment. Restrict internal service endpoints to trusted service-to-service traffic before exposing services outside your machine.
