# Blockchain File Integrity System

A tamper-evident file-integrity system that records files' cryptographic hashes
in a **blockchain**. If a file is altered — or if someone tampers with the
records themselves — the system detects it and raises an alert. Useful for
**digital forensics** and **evidence protection**, where proving a file is
unchanged is critical.

Built in pure Python (no external dependencies).

```
record <file>     -> stores the file's SHA-256 hash in a new block
verify <file>     -> re-hashes the file, compares to its record
validate          -> checks the whole chain for tampering
list              -> shows all recorded files
```

```
INTACT — the file is unchanged since it was recorded.
ALERT  — the file has been MODIFIED since it was recorded!
```

## How it works

### 1. Hashing — a file's fingerprint
Each file is run through **SHA-256**, producing a 64-character fingerprint.
Hashing is *deterministic* (same file → same hash) and shows the *avalanche
effect* (change one byte → the hash changes completely). So comparing a file's
current hash to its recorded hash reveals any modification.

### 2. Chaining — tamper-evident records
Each **block** stores the file's hash, metadata, **and the hash of the previous
block**. Because each block's own hash is computed *including* the previous
block's hash, altering any past record changes its hash, which breaks the link
in every block after it. Tampering with the ledger becomes mathematically
visible — the property that makes a blockchain trustworthy.

```
[Genesis] <- [Block 1] <- [Block 2] <- [Block 3]
              each block's hash depends on the one before it
```

The system therefore detects **two** kinds of tampering:
- the **file** changed on disk (hash mismatch on `verify`)
- the **records** were altered (broken chain on `validate`)

## Usage

```bash
python cli.py record  /path/to/evidence.jpg   # record it
python cli.py verify  /path/to/evidence.jpg   # later: has it changed?
python cli.py validate                        # is the ledger itself intact?
python cli.py list                            # what's been recorded
```

The chain is stored as human-readable JSON in `data/chain.json`.

## Testing

### Automated tests

```bash
python tests/test_integrity.py
```

Expected result: `9/9 tests passed.` They cover hashing, the avalanche effect,
block linking, tamper detection, and save/load round-tripping.

### Try it yourself (tamper-detection demo)

This walkthrough shows the system catching a modified file.

**1. Create a test file**

```bash
echo "This is my important evidence file." > evidence.txt
```

**2. Record it on the chain**

```bash
python cli.py record evidence.txt
```

**3. Verify it — should report INTACT**

```bash
python cli.py verify evidence.txt
```

**4. Change the file.** Either edit `evidence.txt` in any text editor (change a
word, save, close), or run:

```bash
echo "altered" > evidence.txt
```

> Tip: if your terminal shows a `dquote>` prompt, you have an unclosed quote —
> press `Ctrl + C` to cancel, then retype with straight quotes (`"`), not curly
> ones. Editing the file by hand in a text editor avoids quoting entirely and
> works just as well — the system detects the change however it was made.

**5. Verify again — should now report ALERT (MODIFIED)**

```bash
python cli.py verify evidence.txt
```

**6. Confirm the ledger itself is intact**

```bash
python cli.py validate
```

## Project structure

```
blockchain-integrity/
├── src/blockchain.py     # Block + Blockchain: hashing, chaining, validation
├── src/integrity.py      # hash real files; save/load the chain
├── cli.py                # record / verify / validate / list
├── tests/test_integrity.py
└── data/chain.json       # the stored chain (created on first record)
```

## Why a blockchain (and honest limitations)

The blockchain structure gives **tamper-evidence**: you can't quietly rewrite
history without breaking the chain. This implementation is a real chain-of-
hashes, but it is intentionally scoped as a local, single-ledger system:

- **Local, not distributed.** Real public blockchains get their strength from
  many independent copies, so no single party can rewrite the ledger. This runs
  on one machine — it detects tampering but a determined attacker with write
  access could rebuild the whole chain. A natural next step is distributing the
  ledger or anchoring its latest hash to a public chain / timestamping service.
- **No proof-of-work / consensus.** Not needed for a single-writer integrity log,
  and omitted for clarity.
- **Integrity, not confidentiality.** It proves files are *unchanged*; it does
  not encrypt or hide their contents.
- **Trust the recording moment.** It proves a file matches what was recorded —
  it can't vouch for the file *before* it was first recorded.

## What I learned

Cryptographic hashing with SHA-256, the avalanche effect, how chaining hashes
creates tamper-evidence (the real idea behind blockchains), separating pure
ledger logic from file I/O and persistence, and how these primitives apply to
digital-forensics evidence integrity.

---
*Built as part of an ethical-hacking course. Defensive security / digital forensics.*
