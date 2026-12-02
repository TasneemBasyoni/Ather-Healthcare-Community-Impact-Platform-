
from datetime import datetime

from models.blood_request import BloodRequest

from services.blood_request_service import (
    create_request,
    get_hospital_requests,
    get_emergency_requests,
    update_request_status,
    cancel_request as cancel_blood_request,
)

from services.donation_service import get_hospital_donations

from services.verification_service import (
    verify_blood_donation,
    verify_medical_donation,
    get_unverified_blood_donations,
    get_unverified_medical_donations,
)

from utils.validators import (
    is_valid_blood_type,
    is_positive_integer,
    is_valid_date,
)


def hospital_menu(user):
    if not isinstance(user, dict) or user.get("user_id") is None:
        print("Invalid hospital account.")
        return

    while True:
        print("\n" + "=" * 45)
        print("              HOSPITAL MENU")
        print("=" * 45)
        print("1. Create Blood Request")
        print("2. View My Blood Requests")
        print("3. Update Request Status")
        print("4. Cancel Blood Request")
        print("5. Create Emergency Request")
        print("6. View Emergency Requests")
        print("7. View Blood Donations")
        print("8. Verify Blood Donation")
        print("9. Verify Medical Donation")
        print("10. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            create_blood_request(user)

        elif choice == "2":
            view_my_requests(user)

        elif choice == "3":
            update_status(user)

        elif choice == "4":
            cancel_request(user)

        elif choice == "5":
            create_emergency_request(user)

        elif choice == "6":
            view_emergency_requests()

        elif choice == "7":
            view_blood_donations(user)

        elif choice == "8":
            verify_blood(user)

        elif choice == "9":
            verify_medical(user)

        elif choice == "10":
            print("\nLogging out...")
            break

        else:
            print("\nInvalid choice. Please try again.")


# --------------------------------------------------
# REQUEST VALIDATION
# --------------------------------------------------

def _get_request_details():
    blood_type = input("Blood Type: ").strip().upper()
    units_text = input("Units Needed: ").strip()
    request_date = input("Request Date (YYYY-MM-DD): ").strip()

    if not is_valid_blood_type(blood_type):
        print("\nInvalid blood type.")
        return None

    try:
        units_needed = int(units_text)
    except ValueError:
        print("\nUnits needed must be a positive whole number.")
        return None

    if not is_positive_integer(units_needed):
        print("\nUnits needed must be a positive whole number.")
        return None

    if not is_valid_date(request_date):
        print("\nDate must be valid and use YYYY-MM-DD format.")
        return None

    return blood_type, units_needed, request_date


# --------------------------------------------------
# CREATE BLOOD REQUEST
# --------------------------------------------------

def create_blood_request(user):
    print("\n--- Create Blood Request ---")

    details = _get_request_details()
    if details is None:
        return

    blood_type, units_needed, request_date = details

    request = BloodRequest(
        "",
        user["user_id"],
        blood_type,
        units_needed,
        request_date,
    )

    if create_request(request):
        print("\nBlood request created successfully.")
        print("Request ID was generated automatically.")
    else:
        print(
            "\nCould not create request. "
            "Check the request data and try again."
        )


# --------------------------------------------------
# VIEW HOSPITAL REQUESTS
# --------------------------------------------------

def view_my_requests(user):
    print("\n--- My Blood Requests ---")

    requests = get_hospital_requests(user["user_id"])

    if not requests:
        print("No blood requests found.")
        return

    for request in requests:
        print("-" * 35)
        print(f"Request ID: {request.get('request_id')}")
        print(f"Blood Type: {request.get('blood_type')}")
        print(f"Units Needed: {request.get('units_needed')}")
        print(f"Date: {request.get('request_date')}")
        print(f"Emergency: {request.get('is_emergency')}")
        print(f"Status: {request.get('status')}")


# --------------------------------------------------
# UPDATE REQUEST STATUS
# --------------------------------------------------

def update_status(user):
    print("\n--- Update Request Status ---")

    if not request_id:
        print("\nRequest ID is required.")
        return

    print("Allowed statuses: Pending, Approved, Fulfilled, Cancelled")
    status = input("New Status: ").strip()

    success = update_request_status(
        request_id,
        status,
        hospital_id=user["user_id"],
    )

    if success:
        print("\nRequest status updated successfully.")
    else:
        print(
            "\nCould not update request. It may not exist, "
            "belong to your hospital, or use an allowed status."
        )


# --------------------------------------------------
# CANCEL REQUEST
# --------------------------------------------------

def cancel_request(user):
    print("\n--- Cancel Blood Request ---")

    if not request_id:
        print("\nRequest ID is required.")
        return

    success = cancel_blood_request(
        request_id,
        hospital_id=user["user_id"],
    )

    if success:
        print("\nBlood request cancelled successfully.")
    else:
        print(
            "\nCould not cancel request. It may not exist "
            "or may belong to another hospital."
        )


# --------------------------------------------------
# CREATE EMERGENCY REQUEST
# --------------------------------------------------

def create_emergency_request(user):
    print("\n--- Create Emergency Request ---")

    details = _get_request_details()
    if details is None:
        return

    blood_type, units_needed, request_date = details

    request = BloodRequest(
        request_id,
        user["user_id"],
        blood_type,
        units_needed,
        request_date,
        is_emergency=True,
    )

    if create_request(request):
        print("\nEmergency blood request created successfully.")
    else:
        print(
            "\nCould not create emergency request. "
            "Check the request ID and request data."
        )


# --------------------------------------------------
# VIEW EMERGENCY REQUESTS
# --------------------------------------------------

def view_emergency_requests():
    print("\n--- Emergency Requests ---")

    requests = get_emergency_requests()

    if not requests:
        print("No emergency requests found.")
        return

    for request in requests:
        print("-" * 35)
        print(f"Request ID: {request.get('request_id')}")
        print(f"Hospital ID: {request.get('hospital_id')}")
        print(f"Blood Type: {request.get('blood_type')}")
        print(f"Units Needed: {request.get('units_needed')}")
        print(f"Date: {request.get('request_date')}")
        print(f"Status: {request.get('status')}")


# --------------------------------------------------
# VIEW BLOOD DONATIONS
# --------------------------------------------------

def view_blood_donations(user):
    print("\n--- Blood Donations ---")

    donations = get_hospital_donations(user["user_id"])

    if not donations:
        print("No blood donations found.")
        return

    for donation in donations:
        print("-" * 35)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Donor ID: {donation.get('donor_id')}")
        print(f"Blood Type: {donation.get('blood_type')}")
        print(f"Date: {donation.get('donation_date')}")
        print(f"Verified: {donation.get('verified')}")


# --------------------------------------------------
# VERIFY BLOOD DONATION
# --------------------------------------------------

def verify_blood(user):
    print("\n--- Verify Blood Donation ---")

    hospital_id = user["user_id"]
    donations = get_unverified_blood_donations(
        hospital_id=hospital_id
    )

    if not donations:
        print("No unverified blood donations for your hospital.")
        return

    for donation in donations:
        print("-" * 35)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Donor ID: {donation.get('donor_id')}")
        print(f"Blood Type: {donation.get('blood_type')}")
        print(f"Hospital ID: {donation.get('hospital_id')}")

    donation_id = input("\nEnter Donation ID to verify: ").strip()

    if not donation_id:
        print("\nDonation ID is required.")
        return

    success = verify_blood_donation(
        donation_id,
        hospital_id=hospital_id,
    )

    if success:
        print("\nBlood donation verified successfully.")
    else:
        print(
            "\nCould not verify donation. Check that it belongs "
            "to your hospital and has not already been verified."
        )


# --------------------------------------------------
# VERIFY MEDICAL DONATION
# --------------------------------------------------

def verify_medical(user):
    print("\n--- Verify Medical Donation ---")

    hospital_id = user["user_id"]
    donations = get_unverified_medical_donations(
        hospital_id=hospital_id
    )

    if not donations:
        print("No unverified medical donations for your hospital.")
        return

    for donation in donations:
        print("-" * 35)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Donor ID: {donation.get('donor_id')}")
        print(f"Type: {donation.get('donation_type')}")
        print(f"Item: {donation.get('item_name')}")
        print(f"Quantity: {donation.get('quantity')}")
        print(f"Hospital ID: {donation.get('hospital_id')}")

    donation_id = input("\nEnter Donation ID to verify: ").strip()

    if not donation_id:
        print("\nDonation ID is required.")
        return

    success = verify_medical_donation(
        donation_id,
        hospital_id=hospital_id,
    )

    if success:
        print("\nMedical donation verified successfully.")
    else:
        print(
            "\nCould not verify donation. Check that it belongs "
            "to your hospital and has not already been verified."
        )