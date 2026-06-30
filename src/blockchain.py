"""
blockchain.py — a minimal, real blockchain for file-integrity records.

Each block stores a file's SHA-256 hash plus the previous block's hash.
Because every block's own hash is computed *including* the previous hash,
altering any past record breaks the chain from that point onward — which
is exactly what makes tampering detectable.
"""

import hashlib
import json
import time


def sha256(text):
    """Return the SHA-256 hex digest of a string."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Block:
    def __init__(self, index, file_name, file_hash, previous_hash, timestamp=None):
        self.index = index
        self.file_name = file_name
        self.file_hash = file_hash          # fingerprint of the file's contents
        self.previous_hash = previous_hash  # link to the block before this one
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.hash = self.compute_hash()     # this block's own fingerprint

    def compute_hash(self):
        """Hash of this block's contents, INCLUDING the previous block's hash."""
        block_contents = json.dumps({
            "index": self.index,
            "file_name": self.file_name,
            "file_hash": self.file_hash,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
        }, sort_keys=True)
        return sha256(block_contents)

    def to_dict(self):
        return {
            "index": self.index,
            "file_name": self.file_name,
            "file_hash": self.file_hash,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
            "hash": self.hash,
        }

    @staticmethod
    def from_dict(d):
        b = Block(d["index"], d["file_name"], d["file_hash"],
                  d["previous_hash"], d["timestamp"])
        b.hash = d["hash"]   # keep the stored hash (so we can detect tampering)
        return b


class Blockchain:
    def __init__(self):
        self.chain = []
        self._create_genesis_block()

    def _create_genesis_block(self):
        """The first block — has no real predecessor, so previous_hash is '0'."""
        genesis = Block(0, "GENESIS", "0", "0")
        self.chain.append(genesis)

    @property
    def last_block(self):
        return self.chain[-1]

    def add_file_record(self, file_name, file_hash):
        """Append a new block recording a file's hash."""
        new_block = Block(
            index=len(self.chain),
            file_name=file_name,
            file_hash=file_hash,
            previous_hash=self.last_block.hash,
        )
        self.chain.append(new_block)
        return new_block

    def is_valid(self):
        """
        Check the whole chain. Returns (valid: bool, problems: list).
        Detects two kinds of tampering:
          1. a block whose stored hash no longer matches its contents
          2. a broken link (previous_hash doesn't match the real previous block)
        """
        problems = []
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.compute_hash():
                problems.append(
                    f"Block #{current.index} ({current.file_name}): "
                    f"contents were altered (hash mismatch).")

            if current.previous_hash != previous.hash:
                problems.append(
                    f"Block #{current.index}: broken link to previous block.")

        return (len(problems) == 0), problems

    def find_records(self, file_name):
        """Return all blocks recorded for a given file name."""
        return [b for b in self.chain if b.file_name == file_name]
