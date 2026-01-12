#!/bin/bash

echo "Starting Bharat-UPI Services..."

# Start Bank Service
python3 services/bank/main.py > bank.log 2>&1 &
echo "Bank CBS (Port 8001) started."

# Start Switch Service
python3 services/switch/main.py > switch.log 2>&1 &
echo "Central Switch (Port 8002) started."

# Start PSP Service
python3 services/psp/main.py > psp.log 2>&1 &
echo "PSP App (Port 8003) started."

echo "All services running in background. Use 'pkill python' to stop them."
echo "Wait 5 seconds for services to initialize..."
sleep 5
