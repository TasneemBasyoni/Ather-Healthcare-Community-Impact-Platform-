import json
import os
import tempfile

from utils.id_generator import generate_medical_donation_id

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDICAL_DONATIONS_FILE = os.path.join(
    BASE_DIR, "data", "medical_donations.json"
)


def load_medical_donations():
    try:
        with open(
            MEDICAL_DONATIONS_FILE, "r", encoding="utf-8"
        ) as file:
            data = json.load(file)

        if not isinstance(data, list):
            return []

        return [item for item in data if isinstance(item, dict)]

    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError):
        return []


def save_medical_donations(donations):
    if not isinstance(donations, list):
        return False

    directory = os.path.dirname(MEDICAL_DONATIONS_FILE)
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

        os.replace(temp_path, MEDICAL_DONATIONS_FILE)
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


def create_medical_donation(donation):
    if not hasattr(donation, "to_dict"):
        return False

    try:
        donation_data = donation.to_dict()
    except (AttributeError, TypeError, ValueError):
        return False

    if not isinstance(donation_data, dict):
        return False

    donation_id = generate_medical_donation_id()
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

    donations = load_medical_donations()

    if any(
        same_id(item.get("donation_id"), donation_id)
        for item in donations
    ):
        return False

    donation_data["verified"] = False
    donation_data["points_earned"] = 0
    donations.append(donation_data)

    return save_medical_donations(donations)


def get_all_medical_donations():
    return load_medical_donations()


def get_medical_donation_by_id(donation_id):
    if donation_id is None:
        return None

    for donation in load_medical_donations():
        if same_id(donation.get("donation_id"), donation_id):
            return donation

    return None


def get_donor_medical_donations(donor_id):
    if donor_id is None:
        return []

    return [
        donation
        for donation in load_medical_donations()
        if same_id(donation.get("donor_id"), donor_id)
    ]


def verify_medical_donation(donation_id, hospital_id=None):
    from services.verification_service import (
        verify_medical_donation as verify_donation,
    )

    return verify_donation(
        donation_id,
        hospital_id=hospital_id,
    )


def get_unverified_medical_donations(hospital_id=None):
    donations = [
        donation
        for donation in load_medical_donations()
        if donation.get("verified") is not True
    ]

    if hospital_id is None:
        return donations

    return [
        donation
        for donation in donations
        if same_id(donation.get("hospital_id"), hospital_id)
    ]


def delete_medical_donation(donation_id):
    if donation_id is None:
        return False

    donations = load_medical_donations()

    for index, donation in enumerate(donations):
        if not same_id(donation.get("donation_id"), donation_id):
            continue

        if donation.get("verified") is True:
            return False

        updated_donations = donations.copy()
        updated_donations.pop(index)

        return save_medical_donations(updated_donations)

    return False