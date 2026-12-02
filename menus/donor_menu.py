from services.donation_service import (
    create_donation,
    get_donor_donations,
)

from services.medical_donation_service import (
    create_medical_donation,
    get_donor_medical_donations,
)

from services.blood_request_service import (
    get_all_requests,
    get_emergency_requests,
)

from services.points_service import get_user_points

from services.reward_service import (
    get_available_rewards,
    redeem_reward,
    get_user_redemptions,
)

from models.donation import Donation
from models.medical_donation import MedicalDonation


def donor_menu(user):
    while True:
        print("\n" + "=" * 45)
        print("              DONOR MENU")
        print("=" * 45)

        print("1. View Profile")
        print("2. Blood Donation")
        print("3. Donation History")
        print("4. View Blood Requests")
        print("5. View Emergency Requests")
        print("6. View Points")
        print("7. View Rewards")
        print("8. Redeem Reward")
        print("9. View Redemption History")
        print("10. Medical Donation")
        print("11. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_profile(user)

        elif choice == "2":
            make_blood_donation(user)

        elif choice == "3":
            view_donation_history(user)
            view_medical_donation_history(user)

        elif choice == "4":
            view_blood_requests()

        elif choice == "5":
            view_emergency_requests()

        elif choice == "6":
            view_points(user)

        elif choice == "7":
            view_rewards()

        elif choice == "8":
            redeem_user_reward(user)

        elif choice == "9":
            view_redemption_history(user)

        elif choice == "10":
            make_medical_donation(user)

        elif choice == "11":
            print("Logging out...")
            break

        else:
            print("Invalid choice. Please try again.")


def view_profile(user):
    print("\n--- Donor Profile ---")
    print(f"User ID: {user.get('user_id')}")
    print(f"Name: {user.get('name')}")
    print(f"Email: {user.get('email')}")
    print(f"Phone: {user.get('phone')}")
    print(f"National ID: {user.get('national_id', 'Not provided')}")
    print(f"Blood Type: {user.get('blood_type', 'Not specified')}")
    print(f"Points: {get_user_points(user.get('user_id'))}")


def make_blood_donation(user):
    print("\n--- Blood Donation ---")

    hospital_id = input("Hospital ID: ").strip()
    blood_type = user.get("blood_type", "Unknown")
    donation_date = input("Donation Date: ").strip()

    if not hospital_id or not donation_date:
        print("All fields are required.")
        return

    donation = Donation(
        "",
        user.get("user_id"),
        hospital_id,
        blood_type,
        donation_date,
    )

    if create_donation(donation):
        print("Blood donation recorded successfully.")
        print("Donation ID was generated automatically.")
        print("It will need to be verified by the hospital.")
    else:
        print("Could not record the donation.")
        print("Please check the information and try again.")


def make_medical_donation(user):
    print("\n--- Medical Donation ---")

    hospital_id = input("Hospital ID: ").strip()
    donation_type = input(
        "Donation Type (e.g. Medical Supplies, Equipment): "
    ).strip()
    item_name = input("Item Name: ").strip()
    quantity_input = input("Quantity: ").strip()
    donation_date = input("Donation Date: ").strip()

    if not all([
        hospital_id,
        donation_type,
        item_name,
        quantity_input,
        donation_date,
    ]):
        print("All fields are required.")
        return

    try:
        quantity = int(quantity_input)
        if quantity <= 0:
            print("Quantity must be greater than zero.")
            return
    except ValueError:
        print("Quantity must be a whole number.")
        return

    donation = MedicalDonation(
        donation_id="",
        donor_id=user.get("user_id"),
        donation_type=donation_type,
        item_name=item_name,
        quantity=quantity,
        donation_date=donation_date,
        points_earned=0,
        verified=False,
        hospital_id=hospital_id,
    )

    if create_medical_donation(donation):
        print("\nMedical donation recorded successfully!")
        print("Medical Donation ID was generated automatically.")
        print("Status: Waiting for hospital verification.")
        print("Points will be awarded after successful verification.")
    else:
        print("\nCould not record the medical donation.")
        print("Please check the information and try again.")


def view_donation_history(user):
    print("\n--- Blood Donation History ---")

    donations = get_donor_donations(user.get("user_id"))

    if not donations:
        print("No blood donation history found.")
        return

    for donation in donations:
        print("-" * 35)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Hospital ID: {donation.get('hospital_id')}")
        print(f"Blood Type: {donation.get('blood_type')}")
        print(f"Date: {donation.get('donation_date')}")
        print(f"Verified: {donation.get('verified')}")


def view_medical_donation_history(user):
    print("\n--- Medical Donation History ---")

    donations = get_donor_medical_donations(user.get("user_id"))

    if not donations:
        print("No medical donation history found.")
        return

    for donation in donations:
        print("-" * 35)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Hospital ID: {donation.get('hospital_id')}")
        print(f"Donation Type: {donation.get('donation_type')}")
        print(f"Item Name: {donation.get('item_name')}")
        print(f"Quantity: {donation.get('quantity')}")
        print(f"Date: {donation.get('donation_date')}")
        print(f"Verified: {donation.get('verified')}")
        print(f"Points Earned: {donation.get('points_earned', 0)}")


def view_blood_requests():
    print("\n--- Blood Requests ---")

    requests = get_all_requests()

    if not requests:
        print("No blood requests found.")
        return

    for request in requests:
        print("-" * 35)
        print(f"Request ID: {request.get('request_id')}")
        print(f"Hospital ID: {request.get('hospital_id')}")
        print(f"Blood Type: {request.get('blood_type')}")
        print(f"Units Needed: {request.get('units_needed')}")
        print(f"Date: {request.get('request_date')}")
        print(f"Emergency: {request.get('is_emergency')}")
        print(f"Status: {request.get('status')}")


def view_emergency_requests():
    print("\n--- Emergency Blood Requests ---")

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


def view_points(user):
    points = get_user_points(user.get("user_id"))

    print("\n--- My Points ---")
    print(f"Points: {points}")


def view_rewards():
    print("\n--- Available Rewards ---")

    rewards = get_available_rewards()

    if not rewards:
        print("No rewards available.")
        return

    for reward in rewards:
        print("-" * 35)
        print(f"Reward ID: {reward.get('reward_id')}")
        print(f"Name: {reward.get('name')}")
        print(f"Description: {reward.get('description')}")
        print(f"Points Required: {reward.get('points_required')}")
        print(f"Quantity: {reward.get('quantity')}")


def redeem_user_reward(user):
    print("\n--- Redeem Reward ---")

    rewards = get_available_rewards()

    if not rewards:
        print("No rewards available.")
        return

    view_rewards()

    reward_id = input("\nEnter Reward ID: ").strip()
    redemption_date = input("Redemption Date: ").strip()

    if not reward_id or not redemption_date:
        print("Reward ID and redemption date are required.")
        return

    success = redeem_reward(
        user.get("user_id"),
        reward_id,
        redemption_date,
    )

    if success:
        print("Reward redeemed successfully!")
    else:
        print("Could not redeem the reward.")
        print("Check your points, reward ID, or reward availability.")


def view_redemption_history(user):
    print("\n--- Redemption History ---")

    redemptions = get_user_redemptions(user.get("user_id"))

    if not redemptions:
        print("No redemption history found.")
        return

    for redemption in redemptions:
        print("-" * 35)
        print(f"Redemption ID: {redemption.get('redemption_id')}")
        print(f"Reward ID: {redemption.get('reward_id')}")
        print(f"Points Used: {redemption.get('points_used')}")
        print(f"Date: {redemption.get('redemption_date')}")
        print(f"Status: {redemption.get('status')}")