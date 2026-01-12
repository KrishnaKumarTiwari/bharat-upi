from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from typing import Dict, Optional
from decimal import Decimal
import uuid

app = FastAPI(title="Mock Bank CBS")

# In-memory storage for demonstration
# In a real system, this would be a distributed ACID database (e.g., CockroachDB)
accounts: Dict[str, Dict] = {
    "ACC123": {
        "account_number": "1234567890",
        "ifsc": "BHAR0001",
        "balance": Decimal("1000.00"),
        "upi_pin": "1234",
        "status": "ACTIVE"
    },
    "ACC456": {
        "account_number": "0987654321",
        "ifsc": "BHAR0001",
        "balance": Decimal("500.00"),
        "upi_pin": "5678",
        "status": "ACTIVE"
    }
}

# Idempotency storage
processed_requests: Dict[str, Dict] = {}

class DebitRequest(BaseModel):
    account_id: str
    amount: Decimal
    pin: str
    request_id: str

class CreditRequest(BaseModel):
    account_id: str
    amount: Decimal
    request_id: str

@app.get("/accounts/{account_id}/balance")
async def get_balance(account_id: str):
    if account_id not in accounts:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"balance": accounts[account_id]["balance"]}

@app.post("/debit")
async def debit(req: DebitRequest):
    # Idempotency check
    if req.request_id in processed_requests:
        return processed_requests[req.request_id]

    if req.account_id not in accounts:
        raise HTTPException(status_code=404, detail="Account not found")
    
    acc = accounts[req.account_id]
    
    if acc["upi_pin"] != req.pin:
        raise HTTPException(status_code=401, detail="Invalid UPI PIN")
    
    if acc["balance"] < req.amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")
    
    if acc["status"] != "ACTIVE":
        raise HTTPException(status_code=400, detail="Account blocked")

    # Atomic debit (simplified for in-memory)
    acc["balance"] -= req.amount
    
    res = {
        "status": "SUCCESS",
        "auth_code": str(uuid.uuid4()),
        "remaining_balance": acc["balance"]
    }
    
    processed_requests[req.request_id] = res
    return res

@app.post("/credit")
async def credit(req: CreditRequest):
    # Idempotency check
    if req.request_id in processed_requests:
        return processed_requests[req.request_id]

    if req.account_id not in accounts:
        raise HTTPException(status_code=404, detail="Account not found")
    
    acc = accounts[req.account_id]
    
    if acc["status"] != "ACTIVE":
        raise HTTPException(status_code=400, detail="Account blocked")

    # Atomic credit
    acc["balance"] += req.amount
    
    res = {
        "status": "SUCCESS",
        "ack_code": str(uuid.uuid4()),
        "remaining_balance": acc["balance"]
    }
    
    processed_requests[req.request_id] = res
    return res

@app.post("/reverse")
async def reverse(req: CreditRequest):
    # Idempotency check
    if req.request_id in processed_requests:
        return processed_requests[req.request_id]

    if req.account_id not in accounts:
        raise HTTPException(status_code=404, detail="Account not found")
    
    acc = accounts[req.account_id]
    
    # In a reversal, we just credit the money back
    acc["balance"] += req.amount
    
    res = {
        "status": "REVERSED",
        "ack_code": str(uuid.uuid4()),
        "remaining_balance": acc["balance"]
    }
    
    processed_requests[req.request_id] = res
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
