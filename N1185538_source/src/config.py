from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    """
    Central settings object for the hash generation pipeline.

    Rather than scattering numbers and file paths across multiple scripts,
    everything is defined here once. Each script imports the instance it
    needs (DEMO_CONFIG or FULL_CONFIG) and reads from it. If you ever need
    to change a parameter — say, bump the bcrypt work factor — you change
    it in exactly one place and every script picks it up automatically.
    """

    # Where output files are written
    exports_dir: Path

    # Text encoding used when hashing string fields
    sha256_encoding: str

    # Argon2id parameters
    argon2_time_cost: int        # number of iterations
    argon2_memory_cost_kib: int  # RAM required per hash (KiB)
    argon2_parallelism: int      # number of parallel threads
    argon2_hash_len: int         # output digest length (bytes)
    argon2_salt_len: int         # random salt length (bytes)

    # bcrypt parameter
    bcrypt_rounds: int           # work factor; doubles time per +1

    # Dataset sizes
    pii_per_category: int        # entries generated per PII category (×5 categories = total PII)
    secrets_per_combo: int       # secrets generated per length/complexity combination


# Pre-configured instances 
#
#  Import whichever one your script needs:
#      from src.config import DEMO_CONFIG
#      from src.config import FULL_CONFIG

DEMO_CONFIG = Config(
    exports_dir=Path("data/exports/demo"),
    sha256_encoding="utf-8",
    argon2_time_cost=1,
    argon2_memory_cost_kib=262144,   # 256 MiB
    argon2_parallelism=1,
    argon2_hash_len=32,
    argon2_salt_len=16,
    bcrypt_rounds=10,
    pii_per_category=5,             # 5 × 5 categories  = 25 PII entries
    secrets_per_combo=1,            # 52 combos × 1     = 52 secret entries
)

FULL_CONFIG = Config(
    exports_dir=Path("data/exports/full"),
    sha256_encoding="utf-8",
    argon2_time_cost=1,
    argon2_memory_cost_kib=262144,   # 256 MiB
    argon2_parallelism=1,
    argon2_hash_len=32,
    argon2_salt_len=16,
    bcrypt_rounds=10,
    pii_per_category=50,            # 50 × 5 categories = 250 PII entries
    secrets_per_combo=10,           # 52 combos × 10    = 520 secret entries
)
