# Bharat-UPI Requirements

## 1. Functional Requirements
1.  **User Onboarding**: Users can register with a mobile number and link multiple bank accounts.
2.  **VPA (Virtual Payment Address) Creation**: Users can create unique identifiers (e.g., `alice@bharat`).
3.  **VPA Resolution**: The system must resolve a VPA to the corresponding bank account details (IFSC, Account Number).
4.  **P2P Transfer (Peer-to-Peer)**: Transfer money from one VPA to another.
5.  **P2M Transfer (Peer-to-Merchant)**: Transfer money to a merchant VPA (often involves QR codes).
6.  **Transaction History**: Users can view their past transactions.
7.  **Authentication**: Secure transaction authorization using a UPI PIN.
8.  **Balance Inquiry**: Check current balance of linked bank accounts.

## 2. Non-Functional Requirements
1.  **Low Latency**: End-to-end transaction latency must be < 1s for 99th percentile (p99).
2.  **High Availability**: The central switch must have 99.999% availability.
3.  **High Scalability**: Support millions of Transactions Per Second (TPS).
4.  **Consistency**: Transactions must be Atomic, Consistent, Isolated, and Durable (ACID). No "lost" money.
5.  **Globally Distributed**: Handle transactions across different regions with minimal cross-region latency impact.
6.  **Idempotency**: Retrying a transaction should not result in double debits.
7.  **Auditability**: Every transaction must have an immutable audit trail.
