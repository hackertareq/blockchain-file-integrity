"""
test_integrity.py — tests for the blockchain integrity system.

Run with:  python tests/test_integrity.py
"""

import sys
import os
import tempfile

sys.path.insert(0, "src")
from blockchain import Blockchain, sha256
from integrity import hash_file, save_chain, load_chain


def test_hash_is_deterministic():
    assert sha256("hello") == sha256("hello")

def test_hash_changes_completely_on_edit():
    # Avalanche effect: one char difference -> totally different hash.
    a = sha256("hello")
    b = sha256("hellp")
    assert a != b

def test_genesis_block_exists():
    bc = Blockchain()
    assert len(bc.chain) == 1
    assert bc.chain[0].file_name == "GENESIS"

def test_adding_records_links_blocks():
    bc = Blockchain()
    b1 = bc.add_file_record("a.txt", "hash1")
    b2 = bc.add_file_record("b.txt", "hash2")
    assert b1.previous_hash == bc.chain[0].hash   # links to genesis
    assert b2.previous_hash == b1.hash            # links to b1

def test_valid_chain_passes():
    bc = Blockchain()
    bc.add_file_record("a.txt", "hash1")
    bc.add_file_record("b.txt", "hash2")
    valid, problems = bc.is_valid()
    assert valid is True
    assert problems == []

def test_tampering_is_detected():
    bc = Blockchain()
    bc.add_file_record("a.txt", "hash1")
    bc.add_file_record("b.txt", "hash2")
    bc.chain[1].file_hash = "TAMPERED"   # alter a stored record
    valid, problems = bc.is_valid()
    assert valid is False
    assert len(problems) >= 1

def test_hash_real_file():
    with tempfile.NamedTemporaryFile(delete=False, mode="w") as f:
        f.write("evidence content")
        path = f.name
    try:
        h1 = hash_file(path)
        h2 = hash_file(path)
        assert h1 == h2                  # same file, same hash
        assert len(h1) == 64             # SHA-256 hex is 64 chars
    finally:
        os.unlink(path)

def test_file_change_changes_hash():
    with tempfile.NamedTemporaryFile(delete=False, mode="w") as f:
        f.write("original")
        path = f.name
    try:
        h_before = hash_file(path)
        with open(path, "w") as f:
            f.write("modified")
        h_after = hash_file(path)
        assert h_before != h_after
    finally:
        os.unlink(path)

def test_save_and_load_roundtrip():
    bc = Blockchain()
    bc.add_file_record("x.txt", "hashx")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "chain.json")
        save_chain(bc, path)
        loaded = load_chain(path)
        assert len(loaded.chain) == len(bc.chain)
        valid, _ = loaded.is_valid()
        assert valid is True


def run_all():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}: {e}")
        except Exception as e:
            print(f"  ERROR {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} tests passed.")


if __name__ == "__main__":
    run_all()
