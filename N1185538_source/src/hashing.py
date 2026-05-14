import hashlib

import bcrypt
from argon2 import PasswordHasher
from argon2.low_level import Type as Argon2Type


def md5_hex(text: str, encoding: str = "utf-8") -> str:
    return hashlib.md5(text.encode(encoding)).hexdigest()


def sha1_hex(text: str, encoding: str = "utf-8") -> str:
    return hashlib.sha1(text.encode(encoding)).hexdigest()


def sha256_hex(text: str, encoding: str = "utf-8") -> str:
    return hashlib.sha256(text.encode(encoding)).hexdigest()


def argon2id_hash(
    text: str,
    *,
    time_cost: int,
    memory_cost_kib: int,
    parallelism: int,
    hash_len: int,
    salt_len: int,
) -> str:
    """
    Hash text with Argon2id and return the encoded hash string.
    The argon2-cffi encoded string already embeds the salt, parameters,
    and digest — it is everything Hashcat needs in one line.
    """
    ph = PasswordHasher(
        time_cost=time_cost,
        memory_cost=memory_cost_kib,
        parallelism=parallelism,
        hash_len=hash_len,
        salt_len=salt_len,
        type=Argon2Type.ID,
    )
    return ph.hash(text)


def bcrypt_hash(text: str, *, rounds: int) -> str:
    """
    Hash text with bcrypt and return the encoded hash string.
    The bcrypt encoded string already embeds the salt and work factor.
    """
    salt = bcrypt.gensalt(rounds=rounds)
    return bcrypt.hashpw(text.encode("utf-8"), salt).decode("utf-8")
