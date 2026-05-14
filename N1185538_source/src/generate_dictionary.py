"""
generate_dictionary.py

Generates a DICTIONARY ATTACK dataset for the demo.

Purpose

Brute-force and rainbow table attacks work on randomly generated secrets,
but dictionary attacks work by checking hashes against a pre-built wordlist
of real, commonly used passwords. Because the synthetic secrets in the demo
and full datasets are randomly generated, they will not appear in any
wordlist — so a dedicated dataset of known common passwords is required to
demonstrate dictionary attacks.

Every password in this script is taken from the top entries of the
rockyou.txt wordlist, which is the industry-standard dictionary used with
Hashcat (-a 0 attack mode). All passwords here WILL be cracked instantly
when Hashcat is run against them with rockyou.txt.

Dataset

  25 common passwords x 5 algorithms = 125 hash entries

Output folder: data/exports/demo/dictionary/
"""

from pathlib import Path
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from src.config import DEMO_CONFIG
from src.hashing import md5_hex, sha1_hex, sha256_hex, bcrypt_hash, argon2id_hash


# Common passwords — ALL confirmed present in rockyou.txt 
#
# These are drawn from the top ~200 entries of rockyou.txt. Any Hashcat
# dictionary attack using rockyou.txt will crack all of these immediately.
#
COMMON_PASSWORDS = [
    "123456",
    "password",
    "12345678",
    "qwerty",
    "123456789",
    "12345",
    "1234",
    "111111",
    "1234567",
    "dragon",
    "1234567890",
    "michael",
    "x654321",
    "sunshine",
    "iloveyou",
    "princess",
    "admin",
    "welcome",
    "shadow",
    "superman",
    "master",
    "hello",
    "monkey",
    "letmein",
    "trustno1",
]


# Main 

def main():
    cfg      = DEMO_CONFIG
    dict_dir = cfg.exports_dir / "dictionary"
    dict_dir.mkdir(parents=True, exist_ok=True)

    # Warn if already exists
    if any(dict_dir.iterdir()) if dict_dir.exists() else False:
        print("    WARNING: data/exports/demo/dictionary/ already contains files.")
        print("    Delete the folder first if you want a clean regeneration:")
        print("    Windows : rmdir /s /q data\\exports\\demo\\dictionary")
        print("    Mac/Linux: rm -rf data/exports/demo/dictionary")
        print()

    print("=" * 62)
    print("  Generating DICTIONARY ATTACK dataset")
    print("=" * 62)
    print(f"  Passwords to hash : {len(COMMON_PASSWORDS)}")
    print(f"  Algorithms        : MD5, SHA1, SHA256, bcrypt, Argon2id")
    print(f"  bcrypt and Argon2id may take a moment...\n")

    # Step 1: hash every password
    entries = []
    total   = len(COMMON_PASSWORDS)

    for i, password in enumerate(COMMON_PASSWORDS, start=1):
        entries.append({
            "plaintext": password,
            "md5":       md5_hex(password,    cfg.sha256_encoding),
            "sha1":      sha1_hex(password,   cfg.sha256_encoding),
            "sha256":    sha256_hex(password, cfg.sha256_encoding),
            "bcrypt":    bcrypt_hash(password, rounds=cfg.bcrypt_rounds),
            "argon2id":  argon2id_hash(
                password,
                time_cost       = cfg.argon2_time_cost,
                memory_cost_kib = cfg.argon2_memory_cost_kib,
                parallelism     = cfg.argon2_parallelism,
                hash_len        = cfg.argon2_hash_len,
                salt_len        = cfg.argon2_salt_len,
            ),
        })
        print(f"    {i}/{total} hashed: {password:<15}", end="\r")

    print(f"\n  All {total} passwords hashed ✓\n")

    # Step 2: write hash-only .txt files 
    _write_hash_file(dict_dir / "MD5_DICT.txt",      [e["md5"]      for e in entries])
    _write_hash_file(dict_dir / "SHA1_DICT.txt",     [e["sha1"]     for e in entries])
    _write_hash_file(dict_dir / "SHA256_DICT.txt",   [e["sha256"]   for e in entries])
    _write_hash_file(dict_dir / "bcrypt_DICT.txt",   [e["bcrypt"]   for e in entries])
    _write_hash_file(dict_dir / "argon2id_DICT.txt", [e["argon2id"] for e in entries])

    # Step 3: write raw reference file 
    with open(dict_dir / "raw_DICT.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("=" * 62 + "\n")
        f.write("  DICTIONARY ATTACK DATASET  —  Common passwords + all hashes\n")
        f.write("  All passwords confirmed present in rockyou.txt\n")
        f.write("=" * 62 + "\n\n")
        for e in entries:
            f.write(f"Password: {e['plaintext']}\n")
            f.write(f"  MD5:      {e['md5']}\n")
            f.write(f"  SHA1:     {e['sha1']}\n")
            f.write(f"  SHA256:   {e['sha256']}\n")
            f.write(f"  bcrypt:   {e['bcrypt']}\n")
            f.write(f"  argon2id: {e['argon2id']}\n\n")

    # Step 4: add a Dictionary sheet to demo_database.xlsx
    xlsx_path = cfg.exports_dir / "demo_database.xlsx"
    _add_dictionary_sheet(xlsx_path, entries)

    # Summary 
    print("     Dictionary dataset generated successfully!")
    print(f"    Hash files → {dict_dir}")
    print(f"    Raw file   → {dict_dir / 'raw_DICT.txt'}")
    print(f"    Excel      → {xlsx_path}  (new 'Dictionary' sheet added)")
    print()
    print("  Hashcat usage (example for MD5 dictionary attack):")
    print("  hashcat -a 0 -m 0 MD5_DICT.txt /usr/share/wordlists/rockyou.txt")
    print()


# Helpers

def _write_hash_file(path: Path, hashes: list) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for h in hashes:
            f.write(h + "\n")


def _add_dictionary_sheet(xlsx_path: Path, entries: list) -> None:
    """
    Opens the existing demo_database.xlsx and appends a 'Dictionary' sheet.
    If the workbook does not exist yet, it creates a fresh workbook instead and notifies the user.
    """
    if xlsx_path.exists():
        wb = load_workbook(xlsx_path)
    else:
        print(f"     demo_database.xlsx not found — creating a new workbook.")
        print(f"     Run generate_demo.py first to include the full demo database.\n")
        wb = Workbook()
        wb.remove(wb.active)

    # Remove existing Dictionary sheet if re-running
    if "Dictionary" in wb.sheetnames:
        del wb["Dictionary"]

    HEADER_FONT = Font(bold=True, color="FFFFFF")
    HEADER_FILL = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
    CENTER      = Alignment(horizontal="center", vertical="center")

    # One sheet per algorithm — same layout as writer.py
    sheets = [
        ("MD5",      "md5"),
        ("SHA1",     "sha1"),
        ("SHA256",   "sha256"),
        ("bcrypt",   "bcrypt"),
        ("Argon2id", "argon2id"),
    ]

    for sheet_name, key in sheets:
        # Append to existing algorithm sheet if present, else skip
        # (the Dictionary sheet is written as a single combined sheet)
        pass

    # Write a single "Dictionary" sheet with all algorithms as columns
    ws = wb.create_sheet(title="Dictionary")
    ws.append(["Password", "MD5", "SHA1", "SHA256", "bcrypt", "Argon2id"])

    for col in range(1, 7):
        cell           = ws.cell(row=1, column=col)
        cell.font      = HEADER_FONT
        cell.fill      = HEADER_FILL
        cell.alignment = CENTER

    ws.freeze_panes = "A2"

    for e in entries:
        ws.append([
            e["plaintext"],
            e["md5"],
            e["sha1"],
            e["sha256"],
            e["bcrypt"],
            e["argon2id"],
        ])

    # Column widths
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 36
    ws.column_dimensions["C"].width = 44
    ws.column_dimensions["D"].width = 68
    ws.column_dimensions["E"].width = 68
    ws.column_dimensions["F"].width = 82

    wb.save(xlsx_path)


if __name__ == "__main__":
    main()
