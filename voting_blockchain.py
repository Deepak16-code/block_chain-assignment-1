"""
Blockchain Assignment 1: Voting Management System on a Simple Blockchain

A menu-driven console application demonstrating:
- Voter and Candidate registration with duplicate-ID prevention
- Single-vote enforcement (no double-voting)
- SHA-256 Proof-of-Work blockchain storing immutable vote transactions
- Full chain printing (blocks, transactions, nonces, previous & current hashes)
- Chain integrity validation (hash verification, link verification, double-vote audit)

Zero external dependencies — uses Python standard library only.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Tuple


def _now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _normalize_id(raw_id: str) -> str:
    """Normalize IDs consistently to prevent case/whitespace duplicates."""
    return raw_id.strip().upper()


@dataclass
class Voter:
    """Represents a registered voter."""

    voter_id: str
    name: str
    has_voted: bool = False


@dataclass
class Candidate:
    """Represents a registered election candidate."""

    candidate_id: str
    name: str


@dataclass
class Block:
    """Represents a single block in the voting blockchain."""

    index: int
    timestamp: str
    transactions: List[Dict[str, str]]
    previous_hash: str
    nonce: int = 0
    hash: str = field(init=False)

    def __post_init__(self) -> None:
        self.hash = self.compute_hash()

    def compute_hash(self) -> str:
        """Compute SHA-256 hash of the block contents."""
        payload = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def mine(self, difficulty: int) -> None:
        """Find a nonce such that the block hash starts with `difficulty` zeros."""
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.compute_hash()


class VotingBlockchain:
    """Simple Proof-of-Work blockchain managing voters, candidates, and votes."""

    def __init__(self, difficulty: int = 2) -> None:
        if difficulty < 1:
            raise ValueError("Difficulty must be at least 1.")
        self.difficulty: int = difficulty
        self.candidates: Dict[str, Candidate] = {}
        self.voters: Dict[str, Voter] = {}
        self.chain: List[Block] = []
        self._create_genesis_block()

    def _create_genesis_block(self) -> None:
        genesis = Block(
            index=0,
            timestamp=_now_iso(),
            transactions=[
                {
                    "type": "GENESIS",
                    "message": "Voting Blockchain Initialized",
                }
            ],
            previous_hash="0" * 64,
        )
        genesis.mine(self.difficulty)
        self.chain.append(genesis)

    def add_candidate(self, candidate_id: str, name: str) -> Tuple[bool, str]:
        """Register a new candidate. Rejects empty fields and duplicate IDs."""
        cid = _normalize_id(candidate_id)
        clean_name = name.strip()

        if not cid:
            return False, "Candidate ID cannot be empty."
        if not clean_name:
            return False, "Candidate name cannot be empty."
        if cid in self.candidates:
            return False, f"Duplicate Candidate ID '{cid}'. Candidate already exists."

        self.candidates[cid] = Candidate(candidate_id=cid, name=clean_name)
        return True, f"Candidate added: [{cid}] {clean_name}"

    def add_voter(self, voter_id: str, name: str) -> Tuple[bool, str]:
        """Register a new voter. Rejects empty fields and duplicate IDs."""
        vid = _normalize_id(voter_id)
        clean_name = name.strip()

        if not vid:
            return False, "Voter ID cannot be empty."
        if not clean_name:
            return False, "Voter name cannot be empty."
        if vid in self.voters:
            return False, f"Duplicate Voter ID '{vid}'. Voter already exists."

        self.voters[vid] = Voter(voter_id=vid, name=clean_name, has_voted=False)
        return True, f"Voter added: [{vid}] {clean_name}"

    def cast_vote(self, voter_id: str, candidate_id: str) -> Tuple[bool, str, Block | None]:
        """Record a vote in a newly mined block after validating eligibility."""
        vid = _normalize_id(voter_id)
        cid = _normalize_id(candidate_id)

        if vid not in self.voters:
            return False, f"Voter ID '{vid}' is not registered.", None
        if cid not in self.candidates:
            return False, f"Candidate ID '{cid}' does not exist.", None

        voter = self.voters[vid]
        if voter.has_voted:
            return False, f"Double-voting blocked: Voter '{vid}' ({voter.name}) has already voted.", None

        candidate = self.candidates[cid]
        receipt_hash = hashlib.sha256(f"{vid}:{cid}:{_now_iso()}".encode("utf-8")).hexdigest()[:16]

        transaction = {
            "type": "VOTE",
            "voter_id": vid,
            "candidate_id": cid,
            "candidate_name": candidate.name,
            "vote_receipt": receipt_hash,
        }

        new_block = Block(
            index=len(self.chain),
            timestamp=_now_iso(),
            transactions=[transaction],
            previous_hash=self.chain[-1].hash,
        )
        new_block.mine(self.difficulty)
        self.chain.append(new_block)
        voter.has_voted = True

        return (
            True,
            f"Vote recorded in Block #{new_block.index}! Receipt: {receipt_hash}",
            new_block,
        )

    def validate_chain(self) -> Tuple[bool, List[str]]:
        """
        Validate the entire blockchain:
        1. Genesis block has index 0 and previous_hash of 64 zeros.
        2. Every block's stored hash matches its recomputed SHA-256 hash.
        3. Every block's previous_hash matches the preceding block's hash.
        4. Every block meets the Proof-of-Work difficulty requirement.
        5. No voter_id appears in more than one VOTE transaction.
        """
        issues: List[str] = []
        target = "0" * self.difficulty
        seen_voters: set[str] = set()

        if not self.chain:
            return False, ["Blockchain is empty (missing genesis block)."]

        for i, block in enumerate(self.chain):
            if block.index != i:
                issues.append(f"Block {i}: unexpected index {block.index}.")

            expected_hash = block.compute_hash()
            if block.hash != expected_hash:
                issues.append(
                    f"Block #{i}: hash mismatch (stored={block.hash[:16]}..., "
                    f"computed={expected_hash[:16]}...)."
                )

            if not block.hash.startswith(target):
                issues.append(
                    f"Block #{i}: Proof-of-Work invalid (hash does not start with '{target}')."
                )

            if i == 0:
                if block.previous_hash != "0" * 64:
                    issues.append("Genesis block: previous_hash must be 64 zeros.")
            else:
                prev_block = self.chain[i - 1]
                if block.previous_hash != prev_block.hash:
                    issues.append(
                        f"Block #{i}: broken link (previous_hash={block.previous_hash[:16]}..., "
                        f"expected={prev_block.hash[:16]}...)."
                    )

            for tx in block.transactions:
                if tx.get("type") == "VOTE":
                    vid = tx.get("voter_id", "")
                    if vid in seen_voters:
                        issues.append(f"Block #{i}: duplicate vote detected for voter '{vid}'.")
                    seen_voters.add(vid)

        return len(issues) == 0, issues

    def get_tally(self) -> Dict[str, Tuple[str, int]]:
        """Compute current vote counts directly from the blockchain."""
        counts: Dict[str, int] = {cid: 0 for cid in self.candidates}
        for block in self.chain:
            for tx in block.transactions:
                if tx.get("type") == "VOTE":
                    cid = tx.get("candidate_id", "")
                    counts[cid] = counts.get(cid, 0) + 1
        return {
            cid: (
                self.candidates[cid].name if cid in self.candidates else "(Unknown)",
                count,
            )
            for cid, count in counts.items()
        }

    def format_blockchain(self) -> str:
        """Return a readable printout of all blocks, transactions, and live tally."""
        lines: List[str] = []
        lines.append("\n" + "=" * 72)
        lines.append(f"  BLOCKCHAIN CONTENTS ({len(self.chain)} block(s), difficulty={self.difficulty})")
        lines.append("=" * 72)

        for block in self.chain:
            lines.append(f"\n[Block #{block.index}]  Timestamp: {block.timestamp}")
            lines.append(f"  Previous Hash : {block.previous_hash}")
            lines.append(f"  Nonce         : {block.nonce}")
            lines.append(f"  Block Hash    : {block.hash}")
            lines.append("  Transactions  :")
            for tx in block.transactions:
                lines.append(f"    {json.dumps(tx)}")
            lines.append("-" * 72)

        if self.candidates:
            lines.append("  LIVE VOTE TALLY (derived from blockchain)")
            for cid, (cname, count) in sorted(self.get_tally().items()):
                lines.append(f"    [{cid}] {cname:<24} : {count} vote(s)")
        else:
            lines.append("  (No candidates registered yet.)")

        lines.append("=" * 72)
        return "\n".join(lines)


def display_menu() -> None:
    """Display the main interactive menu."""
    print("\n" + "=" * 48)
    print("   BLOCKCHAIN VOTING MANAGEMENT SYSTEM")
    print("=" * 48)
    print("  1. Add Candidate")
    print("  2. Add Voter")
    print("  3. Cast Vote")
    print("  4. Print Blockchain")
    print("  5. Validate Chain")
    print("  6. Exit")
    print("=" * 48)


def main() -> None:
    """Run the menu-driven console loop."""
    system = VotingBlockchain(difficulty=2)
    print("\nWelcome to the Simple Blockchain Voting Management System!")
    print(f"Genesis Block created: {system.chain[0].hash[:20]}...")

    while True:
        display_menu()
        try:
            choice = input("Enter your choice (1-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting Voting Management System. Goodbye!")
            break

        if choice == "1":
            cid = input("Enter Candidate ID: ")
            name = input("Enter Candidate Name: ")
            ok, msg = system.add_candidate(cid, name)
            print(("[OK] " if ok else "[ERROR] ") + msg)

        elif choice == "2":
            vid = input("Enter Voter ID: ")
            name = input("Enter Voter Name: ")
            ok, msg = system.add_voter(vid, name)
            print(("[OK] " if ok else "[ERROR] ") + msg)

        elif choice == "3":
            if not system.candidates:
                print("[ERROR] No candidates registered. Please add a candidate first.")
                continue
            if not system.voters:
                print("[ERROR] No voters registered. Please add a voter first.")
                continue

            print("\nRegistered Candidates:")
            for cid, cand in sorted(system.candidates.items()):
                print(f"  - [{cid}] {cand.name}")

            print("\nRegistered Voters:")
            for vid, v in sorted(system.voters.items()):
                status = "VOTED" if v.has_voted else "ELIGIBLE"
                print(f"  - [{vid}] {v.name} ({status})")

            vid = input("\nEnter Voter ID: ")
            cid = input("Enter Candidate ID to vote for: ")
            ok, msg, block = system.cast_vote(vid, cid)
            print(("[OK] " if ok else "[ERROR] ") + msg)
            if ok and block is not None:
                print(f"     Block Hash: {block.hash}")

        elif choice == "4":
            print(system.format_blockchain())

        elif choice == "5":
            valid, issues = system.validate_chain()
            if valid:
                print(f"[VALID] Blockchain integrity verified across all {len(system.chain)} block(s).")
            else:
                print("[INVALID] Blockchain tampering or corruption detected!")
                for issue in issues:
                    print(f"  - {issue}")

        elif choice == "6":
            print("Exiting Voting Management System. Goodbye!")
            break

        else:
            print("[ERROR] Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
