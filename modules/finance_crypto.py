"""Symmetric field-level encryption (Fernet) for Finance tables."""

import base64
import hashlib
import logging
import os
from decimal import Decimal

from cryptography.fernet import Fernet, InvalidToken

logger = logging.getLogger(__name__)


class CryptoConfigError(RuntimeError):
    """Raised when FINANCE_API_TOKEN is missing or invalid for encryption."""


class DecryptionError(RuntimeError):
    """Raised when decrypting a stored field fails (e.g., InvalidToken)."""


def derive_fernet_key():
    """Derive a 32-byte URL-safe base64 Fernet key deterministically from FINANCE_API_TOKEN."""
    token = os.environ.get("FINANCE_API_TOKEN", "").strip()
    if not token:
        raise CryptoConfigError(
            "FINANCE_API_TOKEN is not configured; cannot initialize finance encryption."
        )
    digest = hashlib.sha256(token.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def get_fernet():
    """Return a configured Fernet cipher instance."""
    return Fernet(derive_fernet_key())


def encrypt_value(value):
    """Encrypt a scalar value (str, int, float, Decimal) to a Fernet ciphertext string."""
    if value is None:
        return None
    if isinstance(value, Decimal):
        raw = format(value, "f")
    else:
        raw = str(value)
    return get_fernet().encrypt(raw.encode("utf-8")).decode("ascii")


def decrypt_value(ciphertext, cast=str):
    """Decrypt a Fernet ciphertext string and cast back to the target Python type.

    Raises DecryptionError on InvalidToken or any decryption/type-casting failure.
    Never falls back to returning raw ciphertext or plaintext.
    """
    if ciphertext is None:
        return None
    try:
        token_bytes = ciphertext.encode("ascii") if isinstance(ciphertext, str) else bytes(ciphertext)
        plaintext = get_fernet().decrypt(token_bytes).decode("utf-8")
        if cast is int:
            return int(float(plaintext))
        if cast is float:
            return float(plaintext)
        return cast(plaintext)
    except CryptoConfigError:
        raise
    except (InvalidToken, Exception) as exc:
        logger.error("Failed to decrypt stored finance field (%s).", type(exc).__name__)
        raise DecryptionError("Failed to decrypt stored finance data.") from exc
