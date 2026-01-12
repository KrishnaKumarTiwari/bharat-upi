from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List
from decimal import Decimal
import httpx
import uuid
import time

app = FastAPI(title="Bharat PSP (Payment App)")

# Mock local storage for user's transaction history
user_transactions: List[Dict] = []

class PaymentRequest(BaseModel):
    sender_vpa: str
    receiver_vpa: str
    amount: Decimal
    pin: str

SWITCH_URL = "http://localhost:8002"

@app.post("/pay")
async def pay(req: PaymentRequest):
    start_time = time.time()
    
    # In a real app, this would be an internal request ID
    request_id = str(uuid.uuid4())
    
    payload = {
        **req.dict(),
        "amount": float(req.amount),
        "request_id": request_id
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{SWITCH_URL}/pay", json=payload, timeout=10.0)
            latency_ms = (time.time() - start_time) * 1000
            
            result = response.json()
            result["latency_ms"] = f"{latency_ms:.2f}ms"
            
            # Save to local history
            user_transactions.append(result)
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail=result.get("detail", "Payment failed"))
            
            return result
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/transactions")
async def get_transactions():
    return user_transactions

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
