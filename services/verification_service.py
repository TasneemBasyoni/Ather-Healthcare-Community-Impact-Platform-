import json
import os
import tempfile

from services.points_service import (
    add_blood_donation_points,
    add_medical_donation_points,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DONATIONS_FILE = os.path.join(BASE_DIR, "data", "donations.json")
MEDICAL_DONATIONS_FILE = os.path.join(
    BASE_DIR, "data", "medical_donations.json"
)


def load_data(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError):
        # Do not overwrite a file that cannot be read safely.
        return []


def save_data(file_path, data):
    """Atomically save a JSON file. Return False if saving fails."""
    if not isinstance(data, list):
        return False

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


def get_unverified_donations(file_path):
    return [
        donation
        for donation in load_data(file_path)
        if isinstance(donation, dict)
        and donation.get("verified") is not True
    ]


def _verify_donation(
    donation_id,
    file_path,
    award_points_function,
    hospital_id=None,
):
    if donation_id is None:
        return False

    donations = load_data(file_path)

    for donation in donations:
        if not isinstance(donation, dict):
            continue

        if not same_id(donation.get("donation_id"), donation_id):
            continue

        # If a hospital ID is provided, enforce ownership when the
        # donation record contains a hospital_id.
        if hospital_id is not None:
            recorded_hospital = donation.get("hospital_id")
            if (
                recorded_hospital is None
                or not same_id(recorded_hospital, hospital_id)
            ):
                return False

        if donation.get("verified") is True:
            return False

        donor_id = donation.get("donor_id")
        if donor_id is None:
            return False

        try:
            awarded = award_points_function(
                donor_id,
                donation_id=donation_id,
            )
        except (OSError, ValueError, TypeError):
            return False

        if not awarded:
            return False

        # Save the verified state only after the points service confirms
        # the award. If saving fails, a retry must not award points again.
        donation["verified"] = True

        return save_data(file_path, donations)

    return False


def verify_blood_donation(donation_id, hospital_id=None):
    return _verify_donation(
        donation_id,
        DONATIONS_FILE,
        add_blood_donation_points,
        hospital_id=hospital_id,
    )


def verify_medical_donation(donation_id, hospital_id=None):
    return _verify_donation(
        donation_id,
        MEDICAL_DONATIONS_FILE,
        add_medical_donation_points,
        hospital_id=hospital_id,
    )


def get_unverified_blood_donations(hospital_id=None):
    donations = get_unverified_donations(DONATIONS_FILE)

    if hospital_id is None:
        return donations

    return [
        donation
        for donation in donations
        if same_id(donation.get("hospital_id"), hospital_id)
    ]


def get_unverified_medical_donations(hospital_id=None):
    donations = get_unverified_donations(MEDICAL_DONATIONS_FILE)

    if hospital_id is None:
        return donations

    return [
        donation
        for donation in donations
        if same_id(donation.get("hospital_id"), hospital_id)
    ]