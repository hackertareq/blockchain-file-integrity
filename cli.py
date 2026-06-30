#!/usr/bin/env python3
"""
cli.py — Blockchain File Integrity System.

Commands:
    python cli.py record  <file>     # record a file's hash on the chain
    python cli.py verify  <file>     # check if a file changed since recording
    python cli.py validate           # check the whole chain for tampering
    python cli.py list                # show all recorded files

The chain is stored in data/chain.json.
"""

import sys
import os

sys.path.insert(0, "src")
from integrity import hash_file, save_chain, load_chain   # noqa: E402

RED = "\033[91m"; GREEN = "\033[92m"; YELLOW = "\033[93m"
BLUE = "\033[94m"; BOLD = "\033[1m"; RESET = "\033[0m"

BANNER = f"""{BOLD}{BLUE}
==================================================
   Blockchain File Integrity System
   tamper-evident records for digital forensics
=================================================={RESET}"""


def cmd_record(args):
    if not args:
        print("Usage: python cli.py record <file>")
        return
    filepath = args[0]
    if not os.path.exists(filepath):
        print(f"{RED}File not found: {filepath}{RESET}")
        return

    bc = load_chain()
    file_hash = hash_file(filepath)
    block = bc.add_file_record(filepath, file_hash)
    save_chain(bc)

    print(f"{GREEN}Recorded on the chain.{RESET}")
    print(f"  Block #     : {block.index}")
    print(f"  File        : {filepath}")
    print(f"  File hash   : {file_hash}")
    print(f"  Block hash  : {block.hash}")
    print(f"  Linked to   : {block.previous_hash[:16]}...")


def cmd_verify(args):
    if not args:
        print("Usage: python cli.py verify <file>")
        return
    filepath = args[0]
    if not os.path.exists(filepath):
        print(f"{RED}File not found: {filepath}{RESET}")
        return

    bc = load_chain()
    records = bc.find_records(filepath)
    if not records:
        print(f"{YELLOW}No record found for {filepath}. Record it first.{RESET}")
        return

    latest = records[-1]                 # most recent recorded hash
    current_hash = hash_file(filepath)

    print(f"  File           : {filepath}")
    print(f"  Recorded hash  : {latest.file_hash[:32]}...")
    print(f"  Current hash   : {current_hash[:32]}...")
    if current_hash == latest.file_hash:
        print(f"\n{GREEN}{BOLD}INTACT — the file is unchanged since it was recorded.{RESET}")
    else:
        print(f"\n{RED}{BOLD}ALERT — the file has been MODIFIED since it was recorded!{RESET}")


def cmd_validate(args):
    bc = load_chain()
    valid, problems = bc.is_valid()
    if valid:
        print(f"{GREEN}{BOLD}Chain is intact.{RESET} "
              f"{len(bc.chain) - 1} record(s), no tampering detected.")
    else:
        print(f"{RED}{BOLD}CHAIN TAMPERING DETECTED:{RESET}")
        for p in problems:
            print(f"  {RED}- {p}{RESET}")


def cmd_list(args):
    bc = load_chain()
    records = [b for b in bc.chain if b.file_name != "GENESIS"]
    if not records:
        print("No files recorded yet.")
        return
    print(f"{BOLD}Recorded files ({len(records)}):{RESET}")
    for b in records:
        print(f"  #{b.index}  {b.file_name}")
        print(f"       hash: {b.file_hash[:32]}...")


COMMANDS = {
    "record": cmd_record,
    "verify": cmd_verify,
    "validate": cmd_validate,
    "list": cmd_list,
}


def main():
    print(BANNER)
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("\nCommands:")
        print("  record <file>    record a file's hash on the chain")
        print("  verify <file>    check if a file changed since recording")
        print("  validate         check the whole chain for tampering")
        print("  list             show all recorded files")
        return
    print()
    COMMANDS[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    main()
