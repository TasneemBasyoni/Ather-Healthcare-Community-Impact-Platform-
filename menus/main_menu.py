
from services.authentication import (
    login_user,
    register_user,
    load_users,
)

from menus.donor_menu import donor_menu
from menus.hospital_menu import hospital_menu
from menus.admin_menu import admin_menu

from models.donor import Donor
from models.hospital import Hospital
from models.admin import Admin

from utils.validators import (
    is_valid_name,
    is_valid_email,
    is_valid_password,
    is_valid_phone,
    is_valid_blood_type,
)


def main_menu():
    """Display the main application menu."""
    while True:
        print("\n" + "=" * 45)
        print("              ATHER")
        print("   Healthcare & Community Impact Platform")
        print("=" * 45)
        print("1. Login")
        print("2. Register")
        print("3. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            login()
        elif choice == "2":
            register()
        elif choice == "3":
            print("\nThank you for using ATHER!")
            break
        else:
            print("\nInvalid choice. Please try again.")


def login():
    """Log in and open the menu for the user's role."""
    print("\n--- Login ---")

    email = input("Email: ").strip()
    password = input("Password: ")

    if not is_valid_email(email):
        print("\nPlease enter a valid email address.")
        return

    user = login_user(email, password)

    if not isinstance(user, dict):
        print("\nInvalid email or password.")
        return

    print("\nLogin successful!")
    print(f"Welcome, {user.get('name', 'User')}!")

    role = user.get("role")

    if role == "Donor":
        donor_menu(user)
    elif role == "Hospital":
        hospital_menu(user)
    elif role == "Admin":
        admin_menu(user)
    else:
        print("\nUnknown user role. Please contact support.")


def register():
    """Register a donor or hospital account."""
    print("\n" + "=" * 40)
    print("             REGISTER")
    print("=" * 40)

    name = input("Name: ").strip()
    email = input("Email: ").strip()
    password = input("Password: ")
    phone = input("Phone: ").strip()

    if not is_valid_name(name):
        print("\nPlease enter a valid name.")
        return

    if not is_valid_email(email):
        print("\nPlease enter a valid email address.")
        return

    if not is_valid_password(password):
        print("\nPassword must contain at least 8 characters.")
        return

    if not is_valid_phone(phone):
        print("\nPlease enter a valid phone number.")
        return

    print("\nChoose Role:")
    print("1. Donor")
    print("2. Hospital")

    role_choice = input("Enter your choice: ").strip()

    if role_choice not in ("1", "2"):
        print("\nInvalid role choice.")
        return

    user_id = get_next_user_id()

    if role_choice == "1":
        national_id = input("Egyptian National ID (14 digits): ").strip()

        if not national_id.isdigit() or len(national_id) != 14:
            print("\nNational ID must contain exactly 14 digits.")
            return

        existing_national_ids = {
            str(item.get("national_id", "")).strip()
            for item in load_users()
            if isinstance(item, dict) and item.get("national_id")
        }
        if national_id in existing_national_ids:
            print("\nThis National ID is already registered.")
            return

        blood_type = input("Blood Type: ").strip().upper()

        if not is_valid_blood_type(blood_type):
            print("\nInvalid blood type.")
            print("Valid types: A+, A-, B+, B-, AB+, AB-, O+, O-")
            return

        user = Donor(
            user_id,
            name,
            email,
            password,
            phone,
            blood_type,
            national_id=national_id,
        )

    else:
        hospital_name = input("Hospital Name: ").strip()
        address = input("Address: ").strip()

        if not is_valid_name(hospital_name) or not address:
            print("\nPlease enter a valid hospital name and address.")
            return

        user = Hospital(
            user_id,
            name,
            email,
            password,
            phone,
            hospital_name,
            address,
        )

    success = register_user(user)

    if success:
        print("\n" + "=" * 40)
        print("      REGISTRATION SUCCESSFUL")
        print("=" * 40)
        print(f"User ID: {user.user_id}")
        print(f"Name: {user.name}")
        print(f"Email: {user.email}")
        print(f"Role: {user.role}")

        if user.role == "Donor":
            print(f"Blood Type: {user.blood_type}")
            print("National ID: registered")

        print("\nYour account has been saved.")
        print("You can now login.")
    else:
        print("\nRegistration failed.")
        print("The email may already be registered, or saving failed.")


def get_next_user_id():
    """Generate the next numeric user ID."""
    users = load_users()
    ids = []

    for user in users:
        if not isinstance(user, dict):
            continue

        user_id = user.get("user_id")

        if isinstance(user_id, int) and not isinstance(user_id, bool):
            ids.append(user_id)
        elif isinstance(user_id, str) and user_id.isdigit():
            ids.append(int(user_id))

    return max(ids, default=0) + 1


if __name__ == "__main__":
    main_menu()