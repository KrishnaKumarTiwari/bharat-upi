import requests
import time
import json
from decimal import Decimal

# Assuming services are running on:
# Bank: 8001
# Switch: 8002
# PSP: 8003

PSP_URL = "http://localhost:8003"
BANK_URL = "http://localhost:8001"

def check_balances():
    alice = requests.get(f"{BANK_URL}/accounts/ACC123/balance").json()
    bob = requests.get(f"{BANK_URL}/accounts/ACC456/balance").json()
    print(f"Current Balances: Alice (ACC123): {alice['balance']}, Bob (ACC456): {bob['balance']}")
    return alice['balance'], bob['balance']

def run_test():
    print("--- Starting Bharat-UPI Transaction Verification ---")
    
    # 1. Check initial balances
    initial_alice, initial_bob = check_balances()
    
    # 2. Initiate Payment: Alice pays Bob 100 units
    payment_payload = {
        "sender_vpa": "alice@bharat",
        "receiver_vpa": "bob@bharat",
        "amount": 100.0,
        "pin": "1234"
    }
    
    print("\nInitiating Payment: Alice (100) -> Bob...")
    try:
        response = requests.post(f"{PSP_URL}/pay", json=payment_payload)
        if response.status_code == 200:
            print(f"✅ Success! Response: {json.dumps(response.json(), indent=2)}")
        else:
            print(f"❌ Failed! Status: {response.status_code}, Error: {response.text}")
            return
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return

    # 3. Verify final balances
    print("\nVerifying Balances after Transaction:")
    final_alice, final_bob = check_balances()
    
    if float(final_alice) == float(initial_alice) - 100.0 and float(final_bob) == float(initial_bob) + 100.0:
        print("\n🎉 TRANSACTION VERIFIED: Balances updated correctly.")
    else:
        print("\n🚨 BALANCE MISMATCH: Integrity check failed.")

def simulate_failure():
    print("\n--- Starting Failure/Reversal Verification ---")
    initial_alice, initial_bob = check_balances()
    
    # 1. Resolve VPA to a non-existent account in the bank to force a credit failure
    # To simulate this, we'll try to pay to a VPA that exists in switch but has a bad account_id for the bank
    # Actually, let's just make a VPA that points to a non-existent account
    # We can inject it into the switch if we had an admin API, but for now let's just use an invalid pin for a 2nd attempt?
    # No, reversal happens on credit failure. Let's add a "bad_vpa" to switch registry for testing.
    
    # Let's pay to a vpa that has an invalid account ID in the bank
    payment_payload = {
        "sender_vpa": "alice@bharat",
        "receiver_vpa": "fail@bharat",
        "amount": 50.0,
        "pin": "1234"
    }
    
    print("\nInitiating Payment to 'fail@bharat' (Expect Credit failure -> Auto-Reversal)...")
    res = requests.post(f"{PSP_URL}/pay", json=payment_payload)
    print(f"Status: {res.status_code}, Response: {res.text}")
    
    # Check balances didn't change
    final_alice, final_bob = check_balances()
    if float(final_alice) == float(initial_alice):
        print("\n✅ SUCCESS: Reversal verified. Alice balance restored to original.")
    else:
        print(f"\n❌ FAILURE: Alice balance mismatch. Expected {initial_alice}, got {final_alice}")

if __name__ == "__main__":
    run_test()
    simulate_failure()
