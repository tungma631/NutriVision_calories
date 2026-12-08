"""Encrypt per-user secrets before storing them in the local SQLite database."""

import base64
import getpass
import hashlib
import platform

from cryptography.fernet import Fernet, InvalidToken

from ..config import settings


def _cipher() -> Fernet:
    identity = f"NutriVision|{getpass.getuser()}|{platform.node()}|{settings.session_secret}"
    key = base64.urlsafe_b64encode(hashlib.sha256(identity.encode("utf-8")).digest())
    return Fernet(key)


def protect_secret(value: str) -> str:
    if not value:
        return ""
    return "fernet:" + _cipher().encrypt(value.encode("utf-8")).decode("ascii")


def unprotect_secret(value: str) -> str:
    if not value:
        return ""
    prefix, encoded = value.split(":", 1)
    if prefix != "fernet":
        raise ValueError("Unsupported encrypted API key format.")
    try:
        return _cipher().decrypt(encoded.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("This API key cannot be decrypted on the current Windows account.") from exc
