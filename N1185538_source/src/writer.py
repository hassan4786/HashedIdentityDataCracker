"""
writer.py

Shared output logic used by both generate_demo.py and generate_full.py.

Responsible for:
  Writing per-algorithm hash-only .txt files to load into Hashcat
  Writing raw reference .txt files
  Building the Excel workbook (one sheet per algorithm)

Neither generate_demo.py nor generate_full.py need to know anything about
file paths or Excel — they just call write_database() with their data.
"""

from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def write_database(
    pii_entries: list,
    secret_entries: list,
    exports_dir: Path,
    db_name: str,
) -> None:
    """
    Write the complete output for one dataset (demo or full).

    Parameters
    
    pii_entries    : list of dicts — keys: label, plaintext, md5, sha1, sha256
    secret_entries : list of dicts — keys: label, plaintext, md5, sha1, sha256,
                                            bcrypt, argon2id
    exports_dir    : root output folder (Path("data/exports/demo"))
    db_name        : "demo" or "full" — used in printed messages and the Excel filename
    """
    pii_dir = exports_dir / "pii"
    ss_dir  = exports_dir / "secrets"
    pii_dir.mkdir(parents=True, exist_ok=True)
    ss_dir.mkdir(parents=True, exist_ok=True)

    # PII: hash-only files
    _write_hash_file(pii_dir / "MD5_PII.txt",    [e["md5"]    for e in pii_entries])
    _write_hash_file(pii_dir / "SHA1_PII.txt",   [e["sha1"]   for e in pii_entries])
    _write_hash_file(pii_dir / "SHA256_PII.txt", [e["sha256"] for e in pii_entries])

    # PII: raw reference file
    with open(pii_dir / "raw_PII.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("=" * 62 + "\n")
        f.write("  PII RAW DATA  —  Plaintext alongside all hashes\n")
        f.write("=" * 62 + "\n\n")
        for e in pii_entries:
            f.write(f"{e['label']}: {e['plaintext']}\n")
            f.write(f"  MD5:    {e['md5']}\n")
            f.write(f"  SHA1:   {e['sha1']}\n")
            f.write(f"  SHA256: {e['sha256']}\n\n")

    # Secrets: hash-only files
    _write_hash_file(ss_dir / "MD5_SS.txt",      [e["md5"]      for e in secret_entries])
    _write_hash_file(ss_dir / "SHA1_SS.txt",     [e["sha1"]     for e in secret_entries])
    _write_hash_file(ss_dir / "SHA256_SS.txt",   [e["sha256"]   for e in secret_entries])
    _write_hash_file(ss_dir / "bcrypt_SS.txt",   [e["bcrypt"]   for e in secret_entries])
    _write_hash_file(ss_dir / "argon2id_SS.txt", [e["argon2id"] for e in secret_entries])

    # Secrets: raw reference file
    with open(ss_dir / "raw_SS.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write("=" * 62 + "\n")
        f.write("  SYNTHETIC SECRETS RAW DATA  —  Plaintext alongside all hashes\n")
        f.write("=" * 62 + "\n\n")
        for e in secret_entries:
            f.write(f"{e['label']}: {e['plaintext']}\n")
            f.write(f"  MD5:      {e['md5']}\n")
            f.write(f"  SHA1:     {e['sha1']}\n")
            f.write(f"  SHA256:   {e['sha256']}\n")
            f.write(f"  bcrypt:   {e['bcrypt']}\n")
            f.write(f"  argon2id: {e['argon2id']}\n\n")

    # Excel workbook
    _write_excel(exports_dir / f"{db_name}_database.xlsx", pii_entries, secret_entries)

    # Summary
    print(f"\n  {db_name.upper()} database generated successfully!")
    print(f"    PII files    → {pii_dir}")
    print(f"    Secret files → {ss_dir}")
    print(f"    Excel        → {exports_dir / f'{db_name}_database.xlsx'}")
    print()


# Internal helpers 

def _write_hash_file(path: Path, hashes: list) -> None:
    """Write a plain list of hashes, one per line."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for h in hashes:
            f.write(h + "\n")


def _write_excel(path: Path, pii_entries: list, secret_entries: list) -> None:
    """
    Build an Excel workbook with one sheet per hashing algorithm.

    Sheet layout
    
    MD5, SHA1, SHA256  ->  PII rows  +  Secret rows
    bcrypt, Argon2id   ->  Secret rows only
                          (KDFs are only applied to secrets, not general PII)

    Columns: Dataset | Label | Plaintext | Hash
    """
    wb = Workbook()
    wb.remove(wb.active)   # remove the blank default sheet Excel adds

    HEADER_FONT = Font(bold=True, color="FFFFFF")
    HEADER_FILL = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
    CENTER      = Alignment(horizontal="center", vertical="center")

    
    sheets = [
        ("MD5",      "md5",      True),
        ("SHA1",     "sha1",     True),
        ("SHA256",   "sha256",   True),
        ("bcrypt",   "bcrypt",   False),
        ("Argon2id", "argon2id", False),
    ]

    for sheet_name, key, include_pii in sheets:
        ws = wb.create_sheet(title=sheet_name)

        # Header row
        ws.append(["Dataset", "Label", "Plaintext", "Hash"])
        for col in range(1, 5):
            cell            = ws.cell(row=1, column=col)
            cell.font       = HEADER_FONT
            cell.fill       = HEADER_FILL
            cell.alignment  = CENTER

        ws.freeze_panes = "A2"   # keep header visible when scrolling

        # PII rows (only for MD5, SHA1, SHA256)
        if include_pii:
            for e in pii_entries:
                ws.append(["PII", e["label"], e["plaintext"], e[key]])

        # Secret rows (all five algorithms)
        for e in secret_entries:
            ws.append(["Secret", e["label"], e["plaintext"], e[key]])

        # Column widths
        ws.column_dimensions["A"].width = 10
        ws.column_dimensions["B"].width = 40
        ws.column_dimensions["C"].width = 20
        ws.column_dimensions["D"].width = 82

    wb.save(path)
