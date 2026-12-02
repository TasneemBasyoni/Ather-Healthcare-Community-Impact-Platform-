import re
from datetime import datetime


VALID_BLOOD_TYPES = {
    "A+", "A-", "B+", "B-",
    "AB+", "AB-", "O+", "O-"
}


def is_valid_name(name):
    """Check that a name is not empty and not too long."""
    return (
        isinstance(name, str)
        and bool(name.strip())
        and len(name.strip()) <= 100
    )


def is_valid_email(email):
    """Check whether an email has a basic valid format."""
    if not isinstance(email, str):
        return False

    email = email.strip()
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    return bool(re.fullmatch(pattern, email))


def is_valid_password(password):
    """Check basic password requirements."""
    return (
        isinstance(password, str)
        and len(password) >= 8
        and not password.isspace()
    )


def is_valid_phone(phone):
    """Check a phone number containing 7 to 15 digits."""
    if not isinstance(phone, str):
        return False

    cleaned_phone = re.sub(r"[\s\-()+]", "", phone.strip())

    return (
        cleaned_phone.isdigit()
        and 7 <= len(cleaned_phone) <= 15
    )


def is_valid_blood_type(blood_type):
    """Check whether a blood type is valid."""
    return (
        isinstance(blood_type, str)
        and blood_type.strip().upper() in VALID_BLOOD_TYPES
    )


def is_positive_integer(value):
    """Check whether a value is a positive integer."""
    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value > 0
    )


def is_non_negative_number(value):
    """Check whether a value is a non-negative number."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value >= 0
    )


def is_valid_date(date_string):
    """Check whether a date follows YYYY-MM-DD format."""
    if not isinstance(date_string, str):
        return False

    try:
        datetime.strptime(date_string.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_valid_choice(choice, valid_choices):
    """Check whether a menu choice is allowed."""
    return str(choice).strip() in {
        str(item).strip() for item in valid_choices
    }