
import hashlib
import hmac
import json
import os
import secrets
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERS_FILE = os.path.join(BASE_DIR, "data", "users.json")

HASH_ALGORITHM = "pbkdf2_sha256"
HASH_ITERATIONS = 600_000
SALT_BYTES = 16


def load_users():
    """Load valid user records from the JSON file."""
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return []

        return [user for user in data if isinstance(user, dict)]

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_users(users):
    """Save users atomically using a temporary file."""
    if not isinstance(users, list):
        return False

    directory = os.path.dirname(USERS_FILE)
    os.makedirs(directory, exist_ok=True)
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=directory,
            delete=False,
        ) as file:
            temp_path = file.name
            json.dump(users, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, USERS_FILE)
        return True

    except (OSError, TypeError, ValueError):
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

        return False


def _hash_password(password):
    """Create a salted PBKDF2 password hash."""
    salt = secrets.token_bytes(SALT_BYTES)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS,
    )

    return (
        f"{HASH_ALGORITHM}$"
        f"{HASH_ITERATIONS}$"
        f"{salt.hex()}$"
        f"{password_hash.hex()}"
    )


def _verify_password(password, stored_password):
    """Verify either a modern hash or a legacy plaintext password."""
    if not isinstance(password, str):
        return False, False

    if not isinstance(stored_password, str):
        return False, False

    if not stored_password.startswith(f"{HASH_ALGORITHM}$"):
        # Legacy plaintext password. Upgrade it after successful login.
        return hmac.compare_digest(password, stored_password), True

    try:
        algorithm, iterations_text, salt_hex, hash_hex = (
            stored_password.split("$")
        )

        if algorithm != HASH_ALGORITHM:
            return False, False

        iterations = int(iterations_text)

        # Reject malformed or unexpectedly expensive hash settings.
        if not 100_000 <= iterations <= 2_000_000:
            return False, False

        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)

        if len(salt) != SALT_BYTES or len(expected_hash) != 32:
            return False, False

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        )

        return hmac.compare_digest(actual_hash, expected_hash), False

    except (ValueError, TypeError):
        return False, False


def register_user(user):
    """Register a donor or hospital with a hashed password."""
    if not hasattr(user, "to_dict"):
        return False

    try:
        user_data = user.to_dict()
    except (AttributeError, TypeError, ValueError):
        return False

    if not isinstance(user_data, dict):
        return False

    email = user_data.get("email")
    password = user_data.get("password")
    role = user_data.get("role")

    if not isinstance(email, str) or not email.strip():
        return False

    if not isinstance(password, str) or not password:
        return False

    # Admin accounts must be provisioned through a trusted process,
    # not public registration.
    if role not in ("Donor", "Hospital"):
        return False

    normalized_email = email.strip().lower()
    users = load_users()

    if role == "Donor":
        national_id = user_data.get("national_id")
        if (
            not isinstance(national_id, str)
            or not national_id.isdigit()
            or len(national_id) != 14
        ):
            return False
        if any(
            existing.get("role") == "Donor"
            and str(existing.get("national_id", "")) == national_id
            for existing in users
        ):
            return False

    for existing_user in users:
        existing_email = existing_user.get("email", "")

        if (
            isinstance(existing_email, str)
            and existing_email.strip().lower() == normalized_email
        ):
            return False

    user_data["email"] = normalized_email
    user_data["password"] = _hash_password(password)

    users.append(user_data)

    return save_users(users)


def login_user(email, password):
    """Authenticate a user and upgrade legacy passwords when possible."""
    if (
        not isinstance(email, str)
        or not isinstance(password, str)
        or not email.strip()
    ):
        return None

    normalized_email = email.strip().lower()
    users = load_users()

    for user in users:
        stored_email = user.get("email", "")

        if (
            not isinstance(stored_email, str)
            or stored_email.strip().lower() != normalized_email
        ):
            continue

        stored_password = user.get("password")
        password_ok, is_legacy = _verify_password(
            password,
            stored_password,
        )

        if not password_ok:
            return None

        if is_legacy:
            # Upgrade the existing account's password hash on login.
            user["password"] = _hash_password(password)

            if not save_users(users):
                # Do not block a valid legacy login if the migration
                # cannot be saved. The next login can retry the upgrade.
                user["password"] = stored_password

        # Do not expose the password or password hash to menu code.
        authenticated_user = user.copy()
        authenticated_user.pop("password", None)

        return authenticated_user

    return None


def get_user_by_id(user_id):
    """Find a user by ID without returning password data."""
    if user_id is None:
        return None

    for user in load_users():
        stored_id = user.get("user_id")

        if stored_id is not None and str(stored_id) == str(user_id):
            result = user.copy()
            result.pop("password", None)
            return result

    return None