from services.report_service import display_report
from services.authentication import load_users
from services.blood_request_service import get_all_requests
from services.donation_service import get_all_donations, verify_donation
from services.verification_service import get_unverified_blood_donations
from services.reward_service import get_all_rewards, add_reward
from models.reward import Reward


def admin_menu(user):
    """Display the admin menu."""
    if not isinstance(user, dict) or user.get("role") != "Admin":
        print("\nAccess denied.")
        return

    while True:
        print("\n" + "=" * 45)
        print("              ADMIN MENU")
        print("=" * 45)
        print("1. View All Users")
        print("2. View Blood Requests")
        print("3. View Blood Donations")
        print("4. View Reports & Statistics")
        print("5. View Rewards")
        print("6. Add Reward")
        print("7. Verify Blood Donations")
        print("8. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_users()
        elif choice == "2":
            view_blood_requests()
        elif choice == "3":
            view_blood_donations()
        elif choice == "4":
            display_report()
        elif choice == "5":
            view_rewards()
        elif choice == "6":
            create_reward()
        elif choice == "7":
            verify_blood_donations_menu()
        elif choice == "8":
            print("\nLogging out...")
            break
        else:
            print("\nInvalid choice. Please try again.")


def view_users():
    """Display user records without exposing passwords."""
    print("\n--- All Users ---")
    users = load_users()
    valid_users = [item for item in users if isinstance(item, dict)]

    if not valid_users:
        print("No users found.")
        return

    for user in valid_users:
        print("-" * 40)
        print(f"User ID: {user.get('user_id')}")
        print(f"Name: {user.get('name')}")
        print(f"Email: {user.get('email')}")
        print(f"Phone: {user.get('phone')}")
        print(f"Role: {user.get('role')}")

        if user.get("role") == "Donor":
            print(f"Blood Type: {user.get('blood_type')}")
            print(f"Points: {user.get('points', 0)}")
            print(f"Donations Count: {user.get('donations_count', 0)}")
        elif user.get("role") == "Hospital":
            print(f"Hospital Name: {user.get('hospital_name')}")
            print(f"Address: {user.get('address')}")


def view_blood_requests():
    """Display all blood requests."""
    print("\n--- All Blood Requests ---")
    requests = [
        item for item in get_all_requests()
        if isinstance(item, dict)
    ]

    if not requests:
        print("No blood requests found.")
        return

    for request in requests:
        print("-" * 40)
        print(f"Request ID: {request.get('request_id')}")
        print(f"Hospital ID: {request.get('hospital_id')}")
        print(f"Blood Type: {request.get('blood_type')}")
        print(f"Units Needed: {request.get('units_needed')}")
        print(f"Request Date: {request.get('request_date')}")
        print(f"Emergency: {request.get('is_emergency')}")
        print(f"Status: {request.get('status')}")


def view_blood_donations():
    """Display all blood donations."""
    print("\n--- All Blood Donations ---")
    donations = [
        item for item in get_all_donations()
        if isinstance(item, dict)
    ]

    if not donations:
        print("No blood donations found.")
        return

    for donation in donations:
        print("-" * 40)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Donor ID: {donation.get('donor_id')}")
        print(f"Hospital ID: {donation.get('hospital_id')}")
        print(f"Blood Type: {donation.get('blood_type')}")
        print(f"Donation Date: {donation.get('donation_date')}")
        print(f"Points Earned: {donation.get('points_earned')}")
        print(f"Verified: {donation.get('verified')}")


def verify_blood_donations_menu():
    """Allow the admin to verify a pending blood donation."""
    print("\n--- Verify Blood Donations ---")

    donations = get_unverified_blood_donations()

    if not donations:
        print("No unverified blood donations found.")
        return

    for donation in donations:
        print("-" * 40)
        print(f"Donation ID: {donation.get('donation_id')}")
        print(f"Donor ID: {donation.get('donor_id')}")
        print(f"Hospital ID: {donation.get('hospital_id')}")
        print(f"Blood Type: {donation.get('blood_type')}")
        print(f"Donation Date: {donation.get('donation_date')}")

    donation_id = input(
        "\nEnter the Donation ID to verify, or press Enter to cancel: "
    ).strip()

    if not donation_id:
        print("Verification cancelled.")
        return

    selected = next(
        (
            donation for donation in donations
            if str(donation.get("donation_id")) == donation_id
        ),
        None,
    )

    if selected is None:
        print("Invalid Donation ID or donation is not pending.")
        return

    confirm = input(
        f"Verify donation {donation_id} and award points? (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("Verification cancelled.")
        return

    success = verify_donation(donation_id)

    if success:
        print("Donation verified successfully.")
        print("Points awarded to the donor.")
    else:
        print(
            "Verification failed. The donation may already be verified, "
            "or the points could not be awarded."
        )


def view_rewards():
    """Display all rewards."""
    print("\n--- All Rewards ---")
    rewards = [
        item for item in get_all_rewards()
        if isinstance(item, dict)
    ]

    if not rewards:
        print("No rewards found.")
        return

    for reward in rewards:
        print("-" * 40)
        print(f"Reward ID: {reward.get('reward_id')}")
        print(f"Name: {reward.get('name')}")
        print(f"Description: {reward.get('description')}")
        print(f"Points Required: {reward.get('points_required')}")
        print(f"Quantity: {reward.get('quantity')}")
        print(f"Available: {reward.get('available')}")


def create_reward():
    """Collect and validate reward details before saving."""
    print("\n--- Add Reward ---")

    reward_id = input("Reward ID: ").strip()
    name = input("Reward Name: ").strip()
    description = input("Description: ").strip()

    if not reward_id or not name or not description:
        print("\nReward ID, name, and description are required.")
        return

    try:
        points_required = int(input("Points Required: ").strip())
        quantity = int(input("Quantity: ").strip())
    except ValueError:
        print("\nPlease enter whole numbers for points and quantity.")
        return

    if points_required <= 0:
        print("\nPoints required must be greater than zero.")
        return

    if quantity < 0:
        print("\nQuantity cannot be negative.")
        return

    reward = Reward(
        reward_id,
        name,
        description,
        points_required,
        quantity
    )

    if add_reward(reward):
        print("\nReward added successfully.")
    else:
        print(
            "\nCould not add the reward. "
            "Check the reward ID, values, and data-file permissions."
        )
