"""
integrity.py — hash real files and save/load the chain to disk.

Separates 'how we read files and store the chain' from the pure blockchain
logic in blockchain.py.
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, "src")
from blockchain import Blockchain, Block   # noqa: E402


def hash_file(filepath, chunk_size=65536):
    """Return the SHA-256 hex digest of a file's contents.
    Reads in chunks so even large files don't exhaust memory."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def save_chain(blockchain, path="data/chain.json"):
    """Write the chain to a JSON file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump([b.to_dict() for b in blockchain.chain], f, indent=2)


def load_chain(path="data/chain.json"):
    """Load a chain from disk, or return a fresh one if none exists."""
    bc = Blockchain()
    if not os.path.exists(path):
        return bc
    with open(path) as f:
        data = json.load(f)
    bc.chain = [Block.from_dict(d) for d in data]
    return bc
