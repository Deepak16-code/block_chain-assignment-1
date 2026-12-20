"""Automated test suite for the Blockchain Voting Management System."""

import unittest

from voting_blockchain import VotingBlockchain


class TestVotingBlockchain(unittest.TestCase):
    def setUp(self) -> None:
        self.vb = VotingBlockchain(difficulty=2)

    def test_genesis_block_created(self) -> None:
        self.assertEqual(len(self.vb.chain), 1)
        genesis = self.vb.chain[0]
        self.assertEqual(genesis.index, 0)
        self.assertEqual(genesis.previous_hash, "0" * 64)
        self.assertTrue(genesis.hash.startswith("00"))
        valid, issues = self.vb.validate_chain()
        self.assertTrue(valid, f"Expected valid genesis chain, got {issues}")

    def test_add_candidate_and_duplicate_rejection(self) -> None:
        ok, _ = self.vb.add_candidate("C1", "Alice Rao")
        self.assertTrue(ok)
        ok_dup, msg = self.vb.add_candidate("c1", "Alice Clone")
        self.assertFalse(ok_dup)
        self.assertIn("Duplicate", msg)
        ok_empty, _ = self.vb.add_candidate(" ", "Nobody")
        self.assertFalse(ok_empty)

    def test_add_voter_and_duplicate_rejection(self) -> None:
        ok, _ = self.vb.add_voter("V1", "Rohan Mehta")
        self.assertTrue(ok)
        ok_dup, msg = self.vb.add_voter(" v1 ", "Rohan Duplicate")
        self.assertFalse(ok_dup)
        self.assertIn("Duplicate", msg)
        ok_empty, _ = self.vb.add_voter("V2", "")
        self.assertFalse(ok_empty)

    def test_cast_vote_and_prevent_double_voting(self) -> None:
        self.vb.add_candidate("C1", "Alice Rao")
        self.vb.add_candidate("C2", "Vikram Singh")
        self.vb.add_voter("V1", "Rohan Mehta")
        self.vb.add_voter("V2", "Sneha Iyer")

        # Unknown voter / candidate
        ok, _, _ = self.vb.cast_vote("V999", "C1")
        self.assertFalse(ok)
        ok, _, _ = self.vb.cast_vote("V1", "C999")
        self.assertFalse(ok)

        # Valid votes
        ok1, _, b1 = self.vb.cast_vote("V1", "C1")
        self.assertTrue(ok1)
        self.assertIsNotNone(b1)
        self.assertTrue(self.vb.voters["V1"].has_voted)

        ok2, _, b2 = self.vb.cast_vote("V2", "C1")
        self.assertTrue(ok2)
        self.assertIsNotNone(b2)
        self.assertEqual(b2.previous_hash, b1.hash)

        # Double vote blocked
        ok_double, msg, _ = self.vb.cast_vote("V1", "C2")
        self.assertFalse(ok_double)
        self.assertIn("Double-voting", msg)

        # Tally and chain validity
        tally = self.vb.get_tally()
        self.assertEqual(tally["C1"][1], 2)
        self.assertEqual(tally["C2"][1], 0)
        valid, issues = self.vb.validate_chain()
        self.assertTrue(valid, issues)

    def test_tamper_detection(self) -> None:
        self.vb.add_candidate("C1", "Alice Rao")
        self.vb.add_candidate("C2", "Vikram Singh")
        self.vb.add_voter("V1", "Rohan Mehta")
        self.vb.cast_vote("V1", "C1")

        # Tamper directly with recorded vote inside block #1
        self.vb.chain[1].transactions[0]["candidate_id"] = "C2"
        valid, issues = self.vb.validate_chain()
        self.assertFalse(valid)
        self.assertTrue(any("hash mismatch" in issue for issue in issues))

    def test_broken_previous_hash_detection(self) -> None:
        self.vb.add_candidate("C1", "Alice Rao")
        self.vb.add_voter("V1", "Rohan Mehta")
        self.vb.add_voter("V2", "Sneha Iyer")
        self.vb.cast_vote("V1", "C1")
        self.vb.cast_vote("V2", "C1")

        # Re-hash block 1 without updating block 2's previous_hash
        self.vb.chain[1].nonce += 1
        self.vb.chain[1].hash = self.vb.chain[1].compute_hash()
        self.vb.chain[1].mine(self.vb.difficulty)
        valid, issues = self.vb.validate_chain()
        self.assertFalse(valid)
        self.assertTrue(any("broken link" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
