import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

USERS_FILE = os.path.join(BASE_DIR, "data", "users.json")
DONATIONS_FILE = os.path.join(BASE_DIR, "data", "donations.json")
BLOOD_REQUESTS_FILE = os.path.join(BASE_DIR, "data", "blood_requests.json")
MEDICAL_DONATIONS_FILE = os.path.join(BASE_DIR, "data", "medical_donations.json")
CAMPAIGNS_FILE = os.path.join(BASE_DIR, "data", "campaigns.json")


def load_data(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def get_total_users():
    return len(load_data(USERS_FILE))


def get_total_donations():
    return len(load_data(DONATIONS_FILE))


def get_total_blood_requests():
    return len(load_data(BLOOD_REQUESTS_FILE))


def get_total_medical_donations():
    return len(load_data(MEDICAL_DONATIONS_FILE))


def get_total_campaigns():
    return len(load_data(CAMPAIGNS_FILE))


def get_total_volunteers():
    campaigns = load_data(CAMPAIGNS_FILE)
    volunteer_ids = set()

    for campaign in campaigns:
        volunteers = campaign.get("volunteers", [])

        if isinstance(volunteers, list):
            for user_id in volunteers:
                volunteer_ids.add(str(user_id))

    return len(volunteer_ids)


def get_total_emergency_requests():
    requests = load_data(BLOOD_REQUESTS_FILE)

    return sum(
        1
        for request in requests
        if request.get("is_emergency") is True
    )


def display_report():
    print("\n" + "=" * 45)
    print("          ATHER - REPORTS & STATISTICS")
    print("=" * 45)

    print(f"Total Users: {get_total_users()}")
    print(f"Total Blood Donations: {get_total_donations()}")
    print(f"Total Blood Requests: {get_total_blood_requests()}")
    print(f"Total Emergency Requests: {get_total_emergency_requests()}")
    print(f"Total Medical Donations: {get_total_medical_donations()}")
    print(f"Total Campaigns: {get_total_campaigns()}")
    print(f"Total Volunteers: {get_total_volunteers()}")

    print("=" * 45)