import base64
import hashlib
import hmac
import json
import os
import time
from dataclasses import dataclass


TOKEN_TTL_SECONDS = 60 * 60
PASSWORD_HASH_ITERATIONS = 200_000


@dataclass(frozen=True)
class AuthenticatedUser:
    username: str
    role: str


class AuthenticationError(ValueError):
    pass


class AuthConfigurationError(RuntimeError):
    pass


# Prototype-only accounts. Passwords are salted PBKDF2 hashes, not plaintext.
# Replace this mapping with the sponsor's identity provider for production use.
_USERS = {
    "student": {
        "role": "student",
        "salt": "8f941d948735f4ea495fbd42811dd1cf",
        "password_hash": (
            "905a0e7e008b094694f511f5ece88f29"
            "b4023f758b99509bd26f2d2f6f7cc858"
        ),
    },
    "mentor": {
        "role": "mentor",
        "salt": "ae6242e84658b8d84ba2da305dc84ec2",
        "password_hash": (
            "f2b4aa5291c347346d7a7d7d56742026"
            "001243a3629e1545e70ec003fc7c7c09"
        ),
    },
    "administrator": {
        "role": "administrator",
        "salt": "f4efcc56f68642ab3d7462c5c369e1e8",
        "password_hash": (
            "a58711fd5627ab4529cbffee367c9c4f"
            "ca4b918858b5e922c371446eae545277"
        ),
    },
}


def authenticate(username: str, password: str) -> AuthenticatedUser:
    normalized_username = username.strip().lower()
    account = _USERS.get(normalized_username)
    if account is None or not _password_matches(password, account):
        raise AuthenticationError("Invalid username or password")
    return AuthenticatedUser(
        username=normalized_username,
        role=account["role"],
    )


def issue_access_token(user: AuthenticatedUser) -> str:
    payload = {
        "sub": user.username,
        "role": user.role,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    encoded_payload = _encode(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    )
    signature = hmac.new(
        _signing_secret(),
        encoded_payload.encode(),
        hashlib.sha256,
    ).digest()
    return f"{encoded_payload}.{_encode(signature)}"


def verify_access_token(token: str) -> AuthenticatedUser:
    try:
        encoded_payload, encoded_signature = token.split(".", maxsplit=1)
        supplied_signature = _decode(encoded_signature)
    except (ValueError, UnicodeError) as exc:
        raise AuthenticationError("Invalid access token") from exc

    expected_signature = hmac.new(
        _signing_secret(),
        encoded_payload.encode(),
        hashlib.sha256,
    ).digest()
    if not hmac.compare_digest(supplied_signature, expected_signature):
        raise AuthenticationError("Invalid access token")

    try:
        payload = json.loads(_decode(encoded_payload))
        username = payload["sub"]
        role = payload["role"]
        expires_at = int(payload["exp"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise AuthenticationError("Invalid access token") from exc

    account = _USERS.get(username)
    if expires_at <= int(time.time()) or account is None or account["role"] != role:
        raise AuthenticationError("Invalid or expired access token")
    return AuthenticatedUser(username=username, role=role)


def _password_matches(password: str, account: dict[str, str]) -> bool:
    calculated_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(account["salt"]),
        PASSWORD_HASH_ITERATIONS,
    ).hex()
    return hmac.compare_digest(calculated_hash, account["password_hash"])


def _signing_secret() -> bytes:
    secret = os.getenv("AEROSECURE_AUTH_SECRET", "")
    if len(secret) < 32:
        raise AuthConfigurationError(
            "AEROSECURE_AUTH_SECRET must be set to at least 32 characters"
        )
    return secret.encode()


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()


def _decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)
