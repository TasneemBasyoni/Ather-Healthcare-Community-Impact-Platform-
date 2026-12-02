import json
import os
import tempfile

from utils.id_generator import generate_blood_donation_id

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DONATIONS_FILE = os.path.join(BASE_DIR, "data", "donations.json")


def load_donations():
    """Load donation records without accepting invalid top-level data."""
    try:
        with open(DONATIONS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            return []

        return [item for item in data if isinstance(item, dict)]

    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_donations(donations):
    """Save donations atomically to reduce the risk of file corruption."""
    if not isinstance(donations, list):
        return False

    directory = os.path.dirname(DONATIONS_FILE)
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
            json.dump(donations, file, indent=4, ensure_ascii=False)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, DONATIONS_FILE)
        return True

    except (OSError, TypeError, ValueError):
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

        return False


def same_id(first, second):
    return (
        first is not None
        and second is not None
        and str(first) == str(second)
    )


def create_donation(donation):
    """Create a new unverified blood donation with a unique ID."""
    if not hasattr(donation, "to_dict"):
        return False

    try:
        donation_data = donation.to_dict()
    except (AttributeError, TypeError, ValueError):
        return False

    if not isinstance(donation_data, dict):
        return False

    donation_id = generate_blood_donation_id()
    donation_data["donation_id"] = donation_id
    donor_id = donation_data.get("donor_id")
    hospital_id = donation_data.get("hospital_id")

    if (
        donation_id is None
        or not str(donation_id).strip()
        or donor_id is None
        or hospital_id is None
    ):
        return False

    donations = load_donations()

    if any(
        same_id(item.get("donation_id"), donation_id)
        for item in donations
    ):
        return False

    # Points are only awarded after hospital verification.
    donation_data["verified"] = False
    donation_data["points_earned"] = 0

    donations.append(donation_data)
    return save_donations(donations)


def get_all_donations():
    return load_donations()


def get_donation_by_id(donation_id):
    if donation_id is None:
        return None

    for donation in load_donations():
        if same_id(donation.get("donation_id"), donation_id):
            return donation

    return None


def get_donor_donations(donor_id):
    if donor_id is None:
        return []

    return [
        donation
        for donation in load_donations()
        if same_id(donation.get("donor_id"), donor_id)
    ]


def get_hospital_donations(hospital_id):
    if hospital_id is None:
        return []

    return [
        donation
        for donation in load_donations()
        if same_id(donation.get("hospital_id"), hospital_id)
    ]


def verify_donation(donation_id, hospital_id=None):
    """Verify a donation; optionally enforce hospital ownership."""
    from services.verification_service import verify_blood_donation

    return verify_blood_donation(
        donation_id,
        hospital_id=hospital_id,
    )


def delete_donation(donation_id):
    """
    Delete an unverified donation only.

    Verified donations are retained so their audit history and points
    transaction references are not orphaned.
    """
    if donation_id is None:
        return False

    donations = load_donations()

    for index, donation in enumerate(donations):
        if not same_id(donation.get("donation_id"), donation_id):
            continue

        if donation.get("verified") is True:
            return False

        updated_donations = donations.copy()
        updated_donations.pop(index)

        return save_donations(updated_donations)

    return False