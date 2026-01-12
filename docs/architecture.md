# Bharat-UPI Architecture

## Submodules

### 1. Payment Service Provider (PSP)
- **Role**: Front-end application/backend that initiates the transaction request.
- **Components**: User profile management, PIN entry handler, transaction history.

### 2. Central Switch (The "Bharat Switch")
- **Role**: The orchestrator and router. Similar to NPCI in India.
- **Components**:
    - **VPA Registry**: A high-speed directory mapping `vpa` -> `bank_id, account_id`.
    - **Transaction Router**: Orchestrates the debit-then-credit flow.
    - **Security Module**: Validates digital signatures and tokens.

### 3. Remitter Bank (Sender)
- **Role**: Validates funds and debits the sender's account.
- **Components**: Mock CBS (Core Banking System), PIN validation service.

### 4. Beneficiary Bank (Receiver)
- **Role**: Credits the receiver's account.
- **Components**: Mock CBS, Transaction acknowledgement.

## Transaction Flow (P2P)

```mermaid
sequenceDiagram
    participant PSP as PSP App
    participant Switch as Bharat Switch
    participant RBank as Remitter Bank
    participant BBank as Beneficiary Bank

    PSP->>Switch: Transfer(Sender_VPA, Reciever_VPA, Amount, PIN)
    Switch->>Switch: Resolve Reciever_VPA to BBank Account
    Switch->>RBank: Debit Request(Account_ID, Amount, PIN)
    RBank->>RBank: Validate PIN & Funds
    RBank-->>Switch: Debit Success (Auth Code)
    Switch->>BBank: Credit Request(Account_ID, Amount)
    BBank-->>Switch: Credit Success
    Switch-->>PSP: Transaction Successful
```

## Scaling for Globe Scale
- **Read Path Optimization**: VPAs are cached in Redis clusters distributed across regions.
- **Write Path (Hot Path)**: Using a Distributed Transaction Log. The debit and credit are distinct hops.
- **Sharding**: Bank accounts are sharded by region and account ID to prevent hotspots.
- **Asynchronous Reporting**: Notifications and data-warehouse updates happen via Kafka producers without blocking the payment response.
