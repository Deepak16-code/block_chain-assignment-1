# Blockchain Assignment 1 — Voting Management System on a Simple Blockchain

A menu-driven Python console application that implements a **Voting Management System** backed by a **Proof-of-Work SHA-256 blockchain**.



## Features

| Feature | Implementation |
|---|---|
| **Entities** | `Voter(voter_id, name, has_voted)` and `Candidate(candidate_id, name)` |
| **Menu Loop (1–6)** | `1. Add Candidate`, `2. Add Voter`, `3. Cast Vote`, `4. Print Blockchain`, `5. Validate Chain`, `6. Exit` |
| **Input Validation** | Rejects empty fields, duplicate Voter IDs, duplicate Candidate IDs (case-insensitive & trimmed), unregistered IDs, and double-voting |
| **Blockchain Mechanics** | Genesis block, SHA-256 canonical JSON hashing, `previous_hash` linking, Proof-of-Work mining (`difficulty=2`, `"00"` hash prefix) |
| **Chain Validation** | Verifies genesis block, recomputed SHA-256 hashes, `previous_hash` chain links, PoW prefix, and checks for duplicate voter IDs across blocks |
| **Live Tally** | Derived directly from immutable `VOTE` transactions stored inside the blockchain |

## Project Structure

```
.
├── voting_blockchain.py         # Main menu-driven console app
├── test_voting_blockchain.py    # Automated unittest suite
├── screenshots/                 # Terminal output screenshots
├── .gitignore
└── README.md
```

## How to Run

```bash
python voting_blockchain.py
```

### Run Automated Tests

```bash
python -m unittest test_voting_blockchain.py -v
```

## Sample Usage Flow

1. Choose `1` to add candidates (e.g., `C1` – Alice Rao, `C2` – Vikram Singh).
2. Choose `2` to add voters (e.g., `V1` – Rohan Mehta, `V2` – Sneha Iyer).
3. Choose `3` to cast votes (`V1 → C1`, `V2 → C1`). Trying `V1 → C2` is blocked with a double-voting error.
4. Choose `4` to print every block (index, timestamp, previous hash, nonce, block hash, transactions) plus the live vote tally.
5. Choose `5` to validate the full chain integrity.
6. Choose `6` to exit.

## Output Screenshots

### 1. Add Candidate (Genesis Block Initialized)
![Add Candidate](screenshots/01_add_candidate.png)

### 2. Duplicate Candidate Validation & Add Candidate
![Duplicate Candidate Blocked](screenshots/02_duplicate_candidate_blocked.png)

### 3. Add Voters
![Add Voters](screenshots/03_add_voters.png)

### 4. Cast Vote — Unregistered Voter Validation
![Unregistered Voter Error](screenshots/04_cast_vote_error_check.png)

### 5. Cast Vote — Recorded in Mined Block
![Cast Vote Recorded](screenshots/05_cast_vote_recorded.png)

### 6. Print Blockchain & Live Vote Tally
![Print Blockchain and Tally](screenshots/06_print_blockchain_and_tally.png)

### 7. Validate Blockchain Integrity
![Validate Chain](screenshots/07_validate_chain.png)


