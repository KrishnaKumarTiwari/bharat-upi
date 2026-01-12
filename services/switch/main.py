from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
from decimal import Decimal
import httpx
import uuid
import asyncio

app = FastAPI(title="Bharat Central Switch")

# Mock VPA Registry
# In a real system, this would be a global Redis cache
vpa_registry: Dict[str, Dict] = {
    "alice@bharat": {"bank_id": "BANK_A", "account_id": "ACC123", "bank_url": "http://localhost:8001"},
    "bob@bharat": {"bank_id": "BANK_A", "account_id": "ACC456", "bank_url": "http://localhost:8001"},
    "fail@bharat": {"bank_id": "BANK_A", "account_id": "INVALID_ACC", "bank_url": "http://localhost:8001"}
}

# Transaction Log
transactions: Dict[str, Dict] = {}

class TransactionRequest(BaseModel):
    sender_vpa: str
    receiver_vpa: str
    amount: Decimal
    pin: str
    request_id: str

async def call_bank(url: str, endpoint: str, payload: dict):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{url}{endpoint}", json=payload, timeout=5.0)
            return response
        except Exception as e:
            return None

@app.get("/resolve/{vpa}")
async def resolve_vpa(vpa: str):
    if vpa not in vpa_registry:
        raise HTTPException(status_code=404, detail="VPA not found")
    return vpa_registry[vpa]

@app.post("/pay")
async def process_payment(req: TransactionRequest):
    # Idempotency
    if req.request_id in transactions:
        return transactions[req.request_id]

    # 1. Resolve VPA
    if req.sender_vpa not in vpa_registry or req.receiver_vpa not in vpa_registry:
        raise HTTPException(status_code=404, detail="VPA not found")
    
    sender_info = vpa_registry[req.sender_vpa]
    receiver_info = vpa_registry[req.receiver_vpa]

    txn_id = str(uuid.uuid4())
    transactions[req.request_id] = {"status": "INITIATED", "txn_id": txn_id}

    # 2. Debit Remitter Bank
    debit_payload = {
        "account_id": sender_info["account_id"],
        "amount": float(req.amount),
        "pin": req.pin,
        "request_id": f"debit_{req.request_id}"
    }
    
    debit_res = await call_bank(sender_info["bank_url"], "/debit", debit_payload)
    
    if not debit_res or debit_res.status_code != 200:
        error_detail = debit_res.json().get("detail", "Bank connection failed") if debit_res else "Bank connection failed"
        transactions[req.request_id]["status"] = "FAILED"
        transactions[req.request_id]["error"] = error_detail
        raise HTTPException(status_code=400, detail=f"Debit failed: {error_detail}")

    # 3. Credit Beneficiary Bank
    credit_payload = {
        "account_id": receiver_info["account_id"],
        "amount": float(req.amount),
        "request_id": f"credit_{req.request_id}"
    }
    
    credit_res = await call_bank(receiver_info["bank_url"], "/credit", credit_payload)
    
    if not credit_res or credit_res.status_code != 200:
        # CRITICAL: Trigger REVERSAL
        transactions[req.request_id]["status"] = "REVERSING"
        
        reverse_payload = {
            "account_id": sender_info["account_id"],
            "amount": float(req.amount),
            "request_id": f"reverse_{req.request_id}"
        }
        
        # Call reversal on Remitter Bank
        reverse_res = await call_bank(sender_info["bank_url"], "/reverse", reverse_payload)
        
        if reverse_res and reverse_res.status_code == 200:
            transactions[req.request_id]["status"] = "REVERSED"
            raise HTTPException(status_code=500, detail="Credit failed. Transaction has been REVERSED (Refunded).")
        else:
            transactions[req.request_id]["status"] = "MANUAL_INTERVENTION_REQUIRED"
            raise HTTPException(status_code=500, detail="Credit failed AND Reversal failed. Manual intervention needed.")

    # 4. Finalize
    res = {
        "status": "SUCCESS",
        "txn_id": txn_id,
        "sender_vpa": req.sender_vpa,
        "receiver_vpa": req.receiver_vpa,
        "amount": req.amount
    }
    transactions[req.request_id] = res
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
