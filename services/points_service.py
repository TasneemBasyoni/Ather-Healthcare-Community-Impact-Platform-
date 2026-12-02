import json
import os
import tempfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

USERS_FILE = os.path.join(BASE_DIR, "data", "users.json")
DONATIONS_FILE = os.path.join(BASE_DIR, "data", "donations.json")
MEDICAL_DONATIONS_FILE = os.path.join(
    BASE_DIR, "data", "medical_donations.json"
)
POINTS_TRANSACTIONS_FILE = os.path.join(
    BASE_DIR, "data", "points_transactions.json"
)

BLOOD_DONATION_POINTS = 100
MEDICAL_DONATION_POINTS = 50
CAMPAIGN_VOLUNTEERING_POINTS = 30
AWARENESS_CAMPAIGN_POINTS = 20


def is_positive_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value > 0
    )


def load_data(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return (
            [item for item in data if isinstance(item, dict)]
            if isinstance(data, list)
            else []
        )

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_data(file_path, data):
    """Atomically save JSON data. Raise OSError on failure."""
    if not isinstance(data, list):
        raise ValueError("Data must be a list.")

    directory = os.path.dirname(file_path)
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
            json.dump(data, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, file_path)

    except (OSError, TypeError, ValueError):
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise


def save_users(users):
    save_data(USERS_FILE, users)


def _find_user(users, user_id):
    for user in users:
        if (
            isinstance(user, dict)
            and user.get("user_id") is not None
            and str(user["user_id"]) == str(user_id)
        ):
            return user

    return None


def add_points_to_user(user_id, points):
    if user_id is None or not is_positive_number(points):
        return False

    users = load_data(USERS_FILE)
    user = _find_user(users, user_id)

    if user is None:
        return False

    current_points = user.get("points", 0)

    if (
        not isinstance(current_points, (int, float))
        or isinstance(current_points, bool)
        or current_points < 0
    ):
        return False

    user["points"] = current_points + points

    try:
        save_users(users)
        return True
    except (OSError, TypeError, ValueError):
        return False


def get_user_points(user_id):
    if user_id is None:
        return 0

    user = _find_user(load_data(USERS_FILE), user_id)

    if user is None:
        return 0

    points = user.get("points", 0)

    if (
        isinstance(points, (int, float))
        and not isinstance(points, bool)
        and points >= 0
    ):
        return points

    return 0


def deduct_points(user_id, points):
    if user_id is None or not is_positive_number(points):
        return False

    users = load_data(USERS_FILE)
    user = _find_user(users, user_id)

    if user is None:
        return False

    current_points = user.get("points", 0)

    if (
        not isinstance(current_points, (int, float))
        or isinstance(current_points, bool)
        or current_points < points
    ):
        return False

    user["points"] = current_points - points

    try:
        save_users(users)
        return True
    except (OSError, TypeError, ValueError):
        return False


def award_points_once(user_id, points, source_type, source_id):
    """
    Award points once per source record.

    This reduces duplicate awards, but JSON files do not provide a
    transaction across the transaction log and user balance.
    """
    if (
        user_id is None
        or not is_positive_number(points)
        or not isinstance(source_type, str)
        or not source_type.strip()
        or source_id is None
    ):
        return False

    transactions = load_data(POINTS_TRANSACTIONS_FILE)

    for transaction in transactions:
        same_source = (
            transaction.get("source_type") == source_type
            and str(transaction.get("source_id")) == str(source_id)
        )

        if same_source:
            # Existing transaction means the points were already processed.
            return False

    users = load_data(USERS_FILE)
    user = _find_user(users, user_id)

    if user is None:
        return False

    current_points = user.get("points", 0)

    if (
        not isinstance(current_points, (int, float))
        or isinstance(current_points, bool)
        or current_points < 0
    ):
        return False

    original_transactions = [item.copy() for item in transactions]
    original_users = [item.copy() for item in users]

    transactions.append({
        "user_id": user_id,
        "source_type": source_type,
        "source_id": source_id,
        "points": points,
    })

    user["points"] = current_points + points

    # Snapshot files allow a best-effort rollback if the second save fails.
    try:
        save_data(POINTS_TRANSACTIONS_FILE, transactions)
    except (OSError, TypeError, ValueError):
        return False

    try:
        save_users(users)
    except (OSError, TypeError, ValueError):
        try:
            save_data(POINTS_TRANSACTIONS_FILE, original_transactions)
        except (OSError, TypeError, ValueError):
            pass
        return False

    return True


def calculate_blood_donation_points():
    return BLOOD_DONATION_POINTS


def calculate_medical_donation_points():
    return MEDICAL_DONATION_POINTS


def calculate_volunteering_points():
    return CAMPAIGN_VOLUNTEERING_POINTS


def calculate_awareness_points():
    return AWARENESS_CAMPAIGN_POINTS


def add_blood_donation_points(user_id, donation_id=None):
    if donation_id is None:
        return add_points_to_user(user_id, BLOOD_DONATION_POINTS)

    return award_points_once(
        user_id,
        BLOOD_DONATION_POINTS,
        "blood_donation",
        donation_id,
    )


def add_medical_donation_points(user_id, donation_id=None):
    if donation_id is None:
        return add_points_to_user(user_id, MEDICAL_DONATION_POINTS)

    return award_points_once(
        user_id,
        MEDICAL_DONATION_POINTS,
        "medical_donation",
        donation_id,
    )


def add_volunteering_points(user_id):
    return add_points_to_user(
        user_id, CAMPAIGN_VOLUNTEERING_POINTS
    )


def add_awareness_points(user_id):
    return add_points_to_user(
        user_id, AWARENESS_CAMPAIGN_POINTS
    )