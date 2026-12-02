import json
import os
import tempfile

from utils.id_generator import generate_blood_request_id

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOOD_REQUESTS_FILE = os.path.join(
    BASE_DIR, "data", "blood_requests.json"
)

ALLOWED_STATUSES = {
    "Pending",
    "Approved",
    "Fulfilled",
    "Cancelled",
}


def load_data():
    """Load blood requests from disk."""
    try:
        with open(
            BLOOD_REQUESTS_FILE, "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        if not isinstance(data, list):
            return []

        return [item for item in data if isinstance(item, dict)]

    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError):
        return []


def save_data(data):
    """Atomically save requests. Raise an error if saving fails."""
    if not isinstance(data, list):
        raise ValueError("Requests must be stored as a list.")

    directory = os.path.dirname(BLOOD_REQUESTS_FILE)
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

        os.replace(temp_path, BLOOD_REQUESTS_FILE)

    except (OSError, TypeError, ValueError):
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        raise


def same_id(first, second):
    return (
        first is not None
        and second is not None
        and str(first) == str(second)
    )


def create_request(blood_request):
    if not hasattr(blood_request, "to_dict"):
        return False

    try:
        request = blood_request.to_dict()
    except (AttributeError, TypeError, ValueError):
        return False

    if not isinstance(request, dict):
        return False

    request_id = generate_blood_request_id()
    request["request_id"] = request_id
    hospital_id = request.get("hospital_id")
    blood_type = request.get("blood_type")
    units_needed = request.get("units_needed")
    request_date = request.get("request_date")

    if (
        request_id is None
        or not str(request_id).strip()
        or hospital_id is None
        or not str(hospital_id).strip()
    ):
        return False

    if not isinstance(blood_type, str) or not blood_type.strip():
        return False

    if (
        not isinstance(units_needed, int)
        or isinstance(units_needed, bool)
        or units_needed <= 0
    ):
        return False

    if (
        not isinstance(request_date, str)
        or not request_date.strip()
    ):
        return False

    requests = load_data()

    if any(
        same_id(existing.get("request_id"), request_id)
        for existing in requests
    ):
        return False

    request["request_id"] = request_id
    request["hospital_id"] = hospital_id
    request["blood_type"] = blood_type.strip().upper()
    request["request_date"] = request_date.strip()
    request["status"] = "Pending"
    request["is_emergency"] = request.get("is_emergency") is True

    requests.append(request)

    try:
        save_data(requests)
        return True
    except (OSError, TypeError, ValueError):
        return False


def get_all_requests():
    return load_data()


def get_request_by_id(request_id):
    if request_id is None:
        return None

    for request in load_data():
        if same_id(request.get("request_id"), request_id):
            return request

    return None


def get_hospital_requests(hospital_id):
    if hospital_id is None:
        return []

    return [
        request
        for request in load_data()
        if same_id(request.get("hospital_id"), hospital_id)
    ]


def update_request_status(request_id, new_status, hospital_id=None):
    """
    Update request status.

    Pass hospital_id for hospital-menu actions to enforce ownership.
    Calls without hospital_id must only be used by trusted, authorized
    code such as an admin workflow.
    """
    if request_id is None or not isinstance(new_status, str):
        return False

    new_status = new_status.strip()

    if new_status not in ALLOWED_STATUSES:
        return False

    requests = load_data()

    for request in requests:
        if not same_id(request.get("request_id"), request_id):
            continue

        if hospital_id is not None and not same_id(
            request.get("hospital_id"), hospital_id
        ):
            return False

        current_status = request.get("status", "Pending")

        # Cancelled requests cannot be reopened through this function.
        if current_status == "Cancelled" and new_status != "Cancelled":
            return False

        request["status"] = new_status

        try:
            save_data(requests)
            return True
        except (OSError, TypeError, ValueError):
            return False

    return False


def mark_emergency(request_id, hospital_id=None):
    if request_id is None:
        return False

    requests = load_data()

    for request in requests:
        if not same_id(request.get("request_id"), request_id):
            continue

        if hospital_id is not None and not same_id(
            request.get("hospital_id"), hospital_id
        ):
            return False

        if request.get("status") == "Cancelled":
            return False

        request["is_emergency"] = True

        try:
            save_data(requests)
            return True
        except (OSError, TypeError, ValueError):
            return False

    return False


def cancel_request(request_id, hospital_id=None):
    return update_request_status(
        request_id,
        "Cancelled",
        hospital_id=hospital_id,
    )


def get_emergency_requests():
    return [
        request
        for request in load_data()
        if request.get("is_emergency") is True
        and request.get("status") != "Cancelled"
    ]