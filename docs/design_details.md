# Bharat-UPI Design - Models and Interfaces

## Core Models (Pydantic style)

### 1. Account (Bank Side)
```python
class Account(BaseModel):
    id: str
    account_number: str
    ifsc: str
    balance: Decimal
    status: str  # ACTIVE, BLOCKED
    upi_pin: str  # Hashed
```

### 2. VPA (Switch Side)
```python
class VPARegistry(BaseModel):
    vpa: str  # e.g., bob@bharat
    bank_id: str
    account_id: str
    status: str
```

### 3. Transaction (Global)
```python
class Transaction(BaseModel):
    id: str  # Global unique ID
    sender_vpa: str
    receiver_vpa: str
    amount: Decimal
    timestamp: datetime
    status: str  # INITIATED, DEBITED, CREDITED, SUCCESS, FAILED
    debit_auth_code: str  # From remitter bank
    credit_ack_code: str  # From beneficiary bank
```

## Service Interfaces (REST)

### Switch Service
- `POST /v1/resolve-vpa`: Resolves VPA to bank details.
- `POST /v1/initiate-transaction`: Entry point for PSPs.

### Bank Service (CBS)
- `POST /v1/validate-pin`: Checks if PIN is correct.
- `POST /v1/debit`: Atomically checks balance and debits funds.
- `POST /v1/credit`: Atomically credits funds.

### PSP Service
- `POST /v1/pay`: Initiated by user app.
- `GET /v1/transactions`: History for user.

## Scaling Strategy (Design)
- **VPA Sharding**: Switch partitions the VPA registry by the suffix of the VPA (e.g., `@bharat`, `@icici`) to distribute load.
- **Transaction Idempotency**: Every request includes a `request_id`. Banks and Switch store these in a TTL-based cache to prevent duplicate processing.
- **Latency Budget (ms)**:
    - VPA Resolution: 50ms
    - Remitter Debit: 200ms
    - Beneficiary Credit: 200ms
    - Orchestration Overhead: 100ms
    - **Total**: ~550ms (well within 1s target).
